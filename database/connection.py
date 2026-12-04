from contextlib import contextmanager, suppress

import mysql.connector
from mysql.connector import Error


class DatabaseConnectionError(RuntimeError):
    pass


class Database:
    def __init__(self, settings):
        self.settings = settings

    @contextmanager
    def cursor(self, *, write=False, use_database=True):
        settings = self.settings
        options = {'host': settings.host, 'port': settings.port, 'user': settings.user,
                   'password': settings.password, 'connection_timeout': 3,
                   'charset': 'utf8mb4', 'autocommit': False}
        if use_database:
            options['database'] = settings.database
        try:
            connection = mysql.connector.connect(**options)
        except Error as error:
            raise DatabaseConnectionError(
                f'MySQL connection failed at {settings.host}:{settings.port} '
                f'(error {error.errno}). Check the server, credentials, and schema configuration.'
            ) from error
        try:
            cursor = connection.cursor(dictionary=True, buffered=True)
            try:
                yield cursor
                if write:
                    connection.commit()
            except BaseException:
                if write:
                    with suppress(Error):
                        connection.rollback()
                raise
            finally:
                cursor.close()
        finally:
            connection.close()
