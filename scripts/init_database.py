import hashlib
import re
import sys
from pathlib import Path

from mysql.connector import Error

from config.settings import ConfigurationError, Settings
from database.connection import Database, DatabaseConnectionError

SQL_DIRECTORY = Path(__file__).resolve().parents[1] / 'database'
TABLES = {
    'categories': (0, 1), 'ingredients': (1, 3), 'suppliers': (0, 1),
    'supplier_ingredients': (2, 1), 'purchases': (1, 4), 'inventory_batches': (1, 1),
}
SQL_FILES = ('schema.sql', 'triggers.sql', 'seed.sql', 'views.sql', 'procedures.sql')


class InitializationError(RuntimeError):
    pass


def check_version(cursor):
    cursor.execute('SELECT VERSION() AS version')
    version = cursor.fetchone()['version']
    match = re.match(r'(\d+)\.(\d+)\.(\d+)', version)
    if (not match or 'mariadb' in version.lower() or int(match[1]) != 8
            or tuple(map(int, match.groups())) < (8, 0, 16)):
        raise InitializationError(f'MySQL 8.x starting at 8.0.16 is required. Server reports {version}.')
    return version


def run_sql_file(cursor, filename):
    sql = (SQL_DIRECTORY / filename).read_text(encoding='utf-8')
    if not any(line.strip() and not line.lstrip().startswith('--') for line in sql.splitlines()):
        return
    try:
        cursor.execute(sql)
        while cursor.nextset():
            pass
    except Error as error:
        raise InitializationError(f'{filename} failed (MySQL error {error.errno}): {error.msg}') from error


def verify_database(cursor, schema):
    cursor.execute('SELECT TABLE_NAME AS name, ENGINE AS engine, TABLE_COLLATION AS collation '
                   'FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = \'BASE TABLE\'',
                   (schema,))
    tables = {row['name']: row for row in cursor.fetchall()}
    if tables.keys() != TABLES.keys():
        raise InitializationError('The schema does not contain exactly the six foundation tables.')
    cursor.execute('SELECT TABLE_NAME AS name, CONSTRAINT_TYPE AS kind, ENFORCED AS enforced '
                   'FROM information_schema.TABLE_CONSTRAINTS WHERE TABLE_SCHEMA = %s', (schema,))
    constraints = cursor.fetchall()
    cursor.execute('SELECT DISTINCT TABLE_NAME AS name FROM information_schema.COLUMNS '
                   'WHERE TABLE_SCHEMA = %s AND IS_NULLABLE = \'NO\' AND COLUMN_KEY <> \'PRI\'', (schema,))
    required_fields = {row['name'] for row in cursor.fetchall()}
    counts = {}
    for table, (foreign_keys, checks) in TABLES.items():
        table_info = tables[table]
        kinds = [row['kind'] for row in constraints if row['name'] == table and row['enforced'] == 'YES']
        if (table_info['engine'] != 'InnoDB' or not table_info['collation'].startswith('utf8mb4_')
                or 'PRIMARY KEY' not in kinds or 'UNIQUE' not in kinds or table not in required_fields
                or kinds.count('FOREIGN KEY') != foreign_keys or kinds.count('CHECK') != checks):
            raise InitializationError(f'Table or constraint verification failed for {table}.')
        cursor.execute(f'SELECT COUNT(*) AS records FROM `{table}`')
        counts[table] = cursor.fetchone()['records']
        if counts[table] < 3:
            raise InitializationError(f'{table} contains fewer than three records.')
    cursor.execute('SELECT COUNT(*) AS found FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA = %s '
                   'AND TRIGGER_NAME = %s AND EVENT_OBJECT_TABLE = %s AND ACTION_TIMING = %s '
                   'AND EVENT_MANIPULATION = %s', (schema, 'trg_purchase_create_batch', 'purchases', 'AFTER', 'INSERT'))
    if cursor.fetchone()['found'] != 1:
        raise InitializationError('The procurement AFTER INSERT trigger is missing.')
    cursor.execute('SELECT COUNT(*) AS missing FROM purchases p LEFT JOIN inventory_batches b USING (purchase_id) '
                   'WHERE b.batch_id IS NULL')
    if cursor.fetchone()['missing']:
        raise InitializationError('At least one purchase has no inventory batch.')
    return counts


def initialize(settings):
    schema = settings.database
    lock = hashlib.sha256(f'restaurant_inventory:{schema}'.encode()).hexdigest()
    database = Database(settings)
    with database.cursor(write=True, use_database=False) as cursor:
        check_version(cursor)
        cursor.execute('SELECT GET_LOCK(%s, 5) AS acquired', (lock,))
        if cursor.fetchone()['acquired'] != 1:
            raise InitializationError('Another database initializer is running. Try again shortly.')
        cursor.execute('SELECT COUNT(*) AS present FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = %s', (schema,))
        created = not cursor.fetchone()['present']
        if created:
            cursor.execute(f'CREATE DATABASE `{schema}` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci')
        cursor.execute(f'USE `{schema}`')
        if created:
            for filename in SQL_FILES:
                run_sql_file(cursor, filename)
        # MySQL releases the advisory lock when the transaction's connection closes.
        return created, verify_database(cursor, schema)


def main():
    try:
        settings = Settings.load()
        created, counts = initialize(settings)
    except (ConfigurationError, DatabaseConnectionError, InitializationError, Error, OSError) as error:
        print(f'Initialization failed: {error}', file=sys.stderr)
        print('Inspect the configured schema before retrying. MySQL DDL can persist after an error.', file=sys.stderr)
        return 1
    action = 'Created and verified' if created else 'Verified existing schema without changes'
    print(f'{action}: {settings.database}')
    for table, count in counts.items():
        print(f'{table}: {count} records')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
