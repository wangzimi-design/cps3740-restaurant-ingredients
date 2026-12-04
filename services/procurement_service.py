import csv
import datetime as dt
import os
from uuid import uuid4

from mysql.connector import Error, errorcode

from database.connection import DatabaseConnectionError
from repositories.base_repository import (
    DuplicateRecordError,
    RecordNotFoundError,
    ReferencedRecordError,
    RepositoryError,
    ValidationError,
)

ALLOWED_UNITS = ('kg', 'g', 'L', 'ml', 'pcs')


def normalize_unit(raw_unit):
    text = str(raw_unit or '').strip()
    mapping = {
        'kg': 'kg', 'g': 'g', 'l': 'L', 'ml': 'ml', 'pcs': 'pcs',
        'pc': 'pcs', 'piece': 'pcs', 'pieces': 'pcs', 'box': 'pcs',
        'bag': 'pcs', 'bottle': 'pcs', 'pack': 'pcs', 'jug': 'L',
    }
    return mapping.get(text.lower(), 'pcs' if text else 'kg')


def normalize_category_name(raw_cat):
    s = str(raw_cat or '').strip()
    low = s.lower()
    if 'meat' in low or '肉' in s:
        return 'Meats'
    if 'veg' in low or '菜' in s:
        return 'Vegetables'
    if 'fruit' in low or '果' in s:
        return 'Fruits'
    if 'season' in low or 'spice' in low or '调料' in s:
        return 'Seasonings'
    return s or 'Seasonings'


class ProcurementService:
    def __init__(self, database):
        self.database = database

    def _run(self, write=False):
        return self.database.cursor(write=write)

    # ---------- Ingredients CRUD ----------
    def list_ingredients(self, search=''):
        pattern = f"%{search.strip()}%"
        try:
            with self._run() as cur:
                cur.execute(
                    'SELECT i.ingredient_id, i.ingredient_name, i.category_id, c.category_name, '
                    'i.unit, i.reorder_level, i.description '
                    'FROM ingredients i JOIN categories c ON c.category_id = i.category_id '
                    'WHERE i.ingredient_name LIKE %s OR c.category_name LIKE %s '
                    'ORDER BY i.ingredient_name, i.ingredient_id',
                    (pattern, pattern),
                )
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def get_ingredient(self, ingredient_id):
        try:
            with self._run() as cur:
                cur.execute(
                    'SELECT i.ingredient_id, i.ingredient_name, i.category_id, c.category_name, '
                    'i.unit, i.reorder_level, i.description '
                    'FROM ingredients i JOIN categories c ON c.category_id = i.category_id '
                    'WHERE i.ingredient_id = %s',
                    (ingredient_id,),
                )
                return cur.fetchone()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def list_category_names(self):
        try:
            with self._run() as cur:
                cur.execute('SELECT category_id, category_name FROM categories ORDER BY category_name')
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def create_ingredient(self, name, category_name, unit, reorder_level, description=''):
        name = name.strip()
        if not name:
            raise ValidationError('Ingredient name is required.')
        unit = unit.strip()
        if unit not in ALLOWED_UNITS:
            raise ValidationError(f'Unit must be one of {", ".join(ALLOWED_UNITS)}.')
        try:
            reorder = float(reorder_level)
            if reorder < 0:
                raise ValueError
        except ValueError as err:
            raise ValidationError('Reorder level must be a non-negative number.') from err
        try:
            with self._run(write=True) as cur:
                cat_id = self._get_or_create_category(cur, category_name)
                cur.execute(
                    'INSERT INTO ingredients (category_id, ingredient_name, unit, reorder_level, description) '
                    'VALUES (%s, %s, %s, %s, %s)',
                    (cat_id, name, unit, reorder, description.strip() or None),
                )
                return cur.lastrowid
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_DUP_ENTRY:
                raise DuplicateRecordError('An ingredient with this name already exists.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    def update_ingredient(self, ingredient_id, name, category_name, unit, reorder_level, description=''):
        name = name.strip()
        if not name:
            raise ValidationError('Ingredient name is required.')
        unit = unit.strip()
        if unit not in ALLOWED_UNITS:
            raise ValidationError(f'Unit must be one of {", ".join(ALLOWED_UNITS)}.')
        try:
            reorder = float(reorder_level)
            if reorder < 0:
                raise ValueError
        except ValueError as err:
            raise ValidationError('Reorder level must be a non-negative number.') from err
        try:
            with self._run(write=True) as cur:
                cat_id = self._get_or_create_category(cur, category_name)
                cur.execute(
                    'UPDATE ingredients SET category_id=%s, ingredient_name=%s, unit=%s, '
                    'reorder_level=%s, description=%s WHERE ingredient_id=%s',
                    (cat_id, name, unit, reorder, description.strip() or None, ingredient_id),
                )
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_DUP_ENTRY:
                raise DuplicateRecordError('An ingredient with this name already exists.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    def delete_ingredient(self, ingredient_id):
        try:
            with self._run(write=True) as cur:
                cur.execute('DELETE FROM ingredients WHERE ingredient_id = %s', (ingredient_id,))
                if not cur.rowcount:
                    raise RecordNotFoundError('Ingredient not found.')
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_ROW_IS_REFERENCED_2:
                raise ReferencedRecordError('This ingredient is referenced by supplier quotes or purchases.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    # ---------- Suppliers CRUD ----------
    def list_suppliers(self, search=''):
        pattern = f"%{search.strip()}%"
        try:
            with self._run() as cur:
                cur.execute(
                    'SELECT supplier_id, supplier_name, contact_person, phone, email, address '
                    'FROM suppliers WHERE supplier_name LIKE %s OR COALESCE(contact_person, "") LIKE %s '
                    'ORDER BY supplier_name, supplier_id',
                    (pattern, pattern),
                )
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def get_supplier(self, supplier_id):
        try:
            with self._run() as cur:
                cur.execute('SELECT * FROM suppliers WHERE supplier_id = %s', (supplier_id,))
                return cur.fetchone()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def create_supplier(self, name, contact='', phone='', email='', address=''):
        name = name.strip()
        if not name:
            raise ValidationError('Supplier name is required.')
        try:
            with self._run(write=True) as cur:
                cur.execute(
                    'INSERT INTO suppliers (supplier_name, contact_person, phone, email, address) '
                    'VALUES (%s, %s, %s, %s, %s)',
                    (name, contact.strip() or None, phone.strip() or None, email.strip() or None, address.strip() or None),
                )
                return cur.lastrowid
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_DUP_ENTRY:
                raise DuplicateRecordError('A supplier with this name already exists.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    def update_supplier(self, supplier_id, name, contact='', phone='', email='', address=''):
        name = name.strip()
        if not name:
            raise ValidationError('Supplier name is required.')
        try:
            with self._run(write=True) as cur:
                cur.execute(
                    'UPDATE suppliers SET supplier_name=%s, contact_person=%s, phone=%s, email=%s, address=%s '
                    'WHERE supplier_id=%s',
                    (name, contact.strip() or None, phone.strip() or None, email.strip() or None,
                     address.strip() or None, supplier_id),
                )
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_DUP_ENTRY:
                raise DuplicateRecordError('A supplier with this name already exists.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    def delete_supplier(self, supplier_id):
        try:
            with self._run(write=True) as cur:
                cur.execute('DELETE FROM suppliers WHERE supplier_id = %s', (supplier_id,))
                if not cur.rowcount:
                    raise RecordNotFoundError('Supplier not found.')
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_ROW_IS_REFERENCED_2:
                raise ReferencedRecordError('This supplier is referenced in the supplier catalog.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    # ---------- Supplier Catalog CRUD ----------
    def list_catalog(self, search=''):
        pattern = f"%{search.strip()}%"
        try:
            with self._run() as cur:
                cur.execute(
                    'SELECT si.supplier_ingredient_id, s.supplier_name, i.ingredient_name, '
                    'i.unit, si.quoted_unit_price '
                    'FROM supplier_ingredients si '
                    'JOIN suppliers s ON s.supplier_id = si.supplier_id '
                    'JOIN ingredients i ON i.ingredient_id = si.ingredient_id '
                    'WHERE s.supplier_name LIKE %s OR i.ingredient_name LIKE %s '
                    'ORDER BY s.supplier_name, i.ingredient_name',
                    (pattern, pattern),
                )
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def get_catalog_item(self, si_id):
        try:
            with self._run() as cur:
                cur.execute(
                    'SELECT si.supplier_ingredient_id, s.supplier_name, i.ingredient_name, si.quoted_unit_price '
                    'FROM supplier_ingredients si '
                    'JOIN suppliers s ON s.supplier_id = si.supplier_id '
                    'JOIN ingredients i ON i.ingredient_id = si.ingredient_id '
                    'WHERE si.supplier_ingredient_id = %s',
                    (si_id,),
                )
                return cur.fetchone()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def create_catalog_item(self, supplier_name, ingredient_name, quoted_price):
        try:
            price = float(quoted_price)
            if price < 0:
                raise ValueError
        except ValueError as err:
            raise ValidationError('Quoted unit price must be >= 0.') from err
        try:
            with self._run(write=True) as cur:
                cur.execute('SELECT supplier_id FROM suppliers WHERE supplier_name = %s', (supplier_name.strip(),))
                s_row = cur.fetchone()
                if not s_row:
                    raise ValidationError('Supplier does not exist. Create the supplier first.')
                cur.execute('SELECT ingredient_id FROM ingredients WHERE ingredient_name = %s', (ingredient_name.strip(),))
                i_row = cur.fetchone()
                if not i_row:
                    raise ValidationError('Ingredient does not exist. Create the ingredient first.')
                cur.execute(
                    'INSERT INTO supplier_ingredients (supplier_id, ingredient_id, quoted_unit_price) '
                    'VALUES (%s, %s, %s)',
                    (s_row['supplier_id'], i_row['ingredient_id'], price),
                )
                return cur.lastrowid
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_DUP_ENTRY:
                raise DuplicateRecordError('This supplier already has a quote for this ingredient.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    def update_catalog_price(self, si_id, quoted_price):
        try:
            price = float(quoted_price)
            if price < 0:
                raise ValueError
        except ValueError as err:
            raise ValidationError('Quoted unit price must be >= 0.') from err
        try:
            with self._run(write=True) as cur:
                cur.execute('UPDATE supplier_ingredients SET quoted_unit_price = %s WHERE supplier_ingredient_id = %s',
                            (price, si_id))
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def delete_catalog_item(self, si_id):
        try:
            with self._run(write=True) as cur:
                cur.execute('DELETE FROM supplier_ingredients WHERE supplier_ingredient_id = %s', (si_id,))
                if not cur.rowcount:
                    raise RecordNotFoundError('Catalog entry not found.')
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            if err.errno == errorcode.ER_ROW_IS_REFERENCED_2:
                raise ReferencedRecordError('This catalog item has existing purchase receipts.') from err
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    # ---------- Wholesale Purchase Entry & Excel/CSV Batch Import ----------
    def list_purchases(self, search=''):
        pattern = f"%{search.strip()}%"
        try:
            with self._run() as cur:
                cur.execute(
                    'SELECT p.purchase_id, p.purchase_reference, p.purchase_date, p.expiry_date, '
                    'i.ingredient_name, c.category_name, p.purchased_quantity, i.unit, '
                    'p.actual_unit_price, s.supplier_name, b.batch_id, b.remaining_quantity '
                    'FROM purchases p '
                    'JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id '
                    'JOIN ingredients i ON i.ingredient_id = si.ingredient_id '
                    'JOIN categories c ON c.category_id = i.category_id '
                    'JOIN suppliers s ON s.supplier_id = si.supplier_id '
                    'LEFT JOIN inventory_batches b ON b.purchase_id = p.purchase_id '
                    'WHERE i.ingredient_name LIKE %s OR s.supplier_name LIKE %s OR p.purchase_reference LIKE %s '
                    'ORDER BY p.purchase_date DESC, p.purchase_id DESC',
                    (pattern, pattern, pattern),
                )
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def _get_or_create_category(self, cur, category_name):
        clean_name = normalize_category_name(category_name)
        cur.execute('SELECT category_id FROM categories WHERE category_name = %s', (clean_name,))
        row = cur.fetchone()
        if row:
            return row['category_id']
        cur.execute('INSERT INTO categories (category_name, description) VALUES (%s, %s)',
                    (clean_name, f'{clean_name} kitchen ingredients'))
        return cur.lastrowid

    def _get_or_create_supplier(self, cur, supplier_name):
        clean_name = supplier_name.strip()
        cur.execute('SELECT supplier_id FROM suppliers WHERE supplier_name = %s', (clean_name,))
        row = cur.fetchone()
        if row:
            return row['supplier_id']
        cur.execute('INSERT INTO suppliers (supplier_name) VALUES (%s)', (clean_name,))
        return cur.lastrowid

    def _get_or_create_ingredient(self, cur, category_id, name, unit, min_stock):
        clean_name = name.strip()
        cur.execute('SELECT ingredient_id, unit FROM ingredients WHERE ingredient_name = %s', (clean_name,))
        row = cur.fetchone()
        if row:
            cur.execute('UPDATE ingredients SET category_id = %s, reorder_level = %s WHERE ingredient_id = %s',
                        (category_id, min_stock, row['ingredient_id']))
            return row['ingredient_id'], row['unit']
        cur.execute(
            'INSERT INTO ingredients (category_id, ingredient_name, unit, reorder_level) VALUES (%s, %s, %s, %s)',
            (category_id, clean_name, unit, min_stock),
        )
        return cur.lastrowid, unit

    def _get_or_create_supplier_ingredient(self, cur, supplier_id, ingredient_id, unit_price):
        cur.execute(
            'SELECT supplier_ingredient_id FROM supplier_ingredients WHERE supplier_id = %s AND ingredient_id = %s',
            (supplier_id, ingredient_id),
        )
        row = cur.fetchone()
        if row:
            return row['supplier_ingredient_id']
        cur.execute(
            'INSERT INTO supplier_ingredients (supplier_id, ingredient_id, quoted_unit_price) VALUES (%s, %s, %s)',
            (supplier_id, ingredient_id, unit_price),
        )
        return cur.lastrowid

    def record_wholesale_entry(self, data):
        """Insert a purchase into MySQL (trigger creates batch) or merge if exact same batch date & expiry."""
        name = data['name'].strip()
        supplier = data['supplier'].strip()
        if not name or not supplier:
            raise ValidationError('Ingredient Name and Supplier are required.')
        try:
            qty = float(data['qty'])
            min_stock = float(data['min_stock'])
            unit_price = float(data.get('unit_price', 10.0))
            if qty <= 0 or min_stock < 0 or unit_price < 0:
                raise ValueError
            p_date = dt.datetime.strptime(data['purchase_date'].strip(), '%Y-%m-%d').date()
            exp_date = dt.datetime.strptime(data['expiry_date'].strip(), '%Y-%m-%d').date() if data['expiry_date'].strip() else None
            if exp_date and exp_date < p_date:
                raise ValidationError('Expiry Date cannot be earlier than Purchase Date.')
        except ValidationError:
            raise
        except ValueError as err:
            raise ValidationError('Check numeric values (Qty > 0, Min Stock >= 0, Price >= 0) and YYYY-MM-DD dates.') from err

        unit = normalize_unit(data.get('unit', 'kg'))
        cat_name = normalize_category_name(data.get('category', 'Seasonings'))

        try:
            with self._run(write=True) as cur:
                cat_id = self._get_or_create_category(cur, cat_name)
                sup_id = self._get_or_create_supplier(cur, supplier)
                ing_id, actual_unit = self._get_or_create_ingredient(cur, cat_id, name, unit, min_stock)
                si_id = self._get_or_create_supplier_ingredient(cur, sup_id, ing_id, unit_price)

                # Same ingredient + same purchase_date + same expiry_date -> accumulate quantity
                if exp_date is not None:
                    cur.execute(
                        'SELECT p.purchase_id, p.purchase_reference, b.batch_id, b.remaining_quantity '
                        'FROM purchases p '
                        'JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id '
                        'JOIN inventory_batches b ON b.purchase_id = p.purchase_id '
                        'WHERE si.ingredient_id = %s AND p.purchase_date = %s AND p.expiry_date = %s '
                        'LIMIT 1',
                        (ing_id, p_date, exp_date),
                    )
                else:
                    cur.execute(
                        'SELECT p.purchase_id, p.purchase_reference, b.batch_id, b.remaining_quantity '
                        'FROM purchases p '
                        'JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id '
                        'JOIN inventory_batches b ON b.purchase_id = p.purchase_id '
                        'WHERE si.ingredient_id = %s AND p.purchase_date = %s AND p.expiry_date IS NULL '
                        'LIMIT 1',
                        (ing_id, p_date),
                    )
                existing = cur.fetchone()
                if existing:
                    cur.execute(
                        'UPDATE purchases SET purchased_quantity = purchased_quantity + %s, actual_unit_price = %s '
                        'WHERE purchase_id = %s',
                        (qty, unit_price, existing['purchase_id']),
                    )
                    cur.execute(
                        'UPDATE inventory_batches SET remaining_quantity = remaining_quantity + %s '
                        'WHERE batch_id = %s',
                        (qty, existing['batch_id']),
                    )
                    return {
                        'batch_id': existing['batch_id'],
                        'purchase_id': existing['purchase_id'],
                        'purchase_reference': existing['purchase_reference'],
                        'category': cat_name,
                        'unit': actual_unit,
                        'merged': True,
                    }

                ref = f"PO-{p_date.strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}"
                cur.execute(
                    'INSERT INTO purchases (purchase_reference, supplier_ingredient_id, purchase_date, '
                    'purchased_quantity, actual_unit_price, expiry_date) VALUES (%s, %s, %s, %s, %s, %s)',
                    (ref, si_id, p_date, qty, unit_price, exp_date),
                )
                purchase_id = cur.lastrowid
                # Trigger trg_purchase_create_batch automatically inserts into inventory_batches
                cur.execute('SELECT batch_id FROM inventory_batches WHERE purchase_id = %s', (purchase_id,))
                batch = cur.fetchone()
                return {
                    'batch_id': batch['batch_id'] if batch else purchase_id,
                    'purchase_id': purchase_id,
                    'purchase_reference': ref,
                    'category': cat_name,
                    'unit': actual_unit,
                    'merged': False,
                }
        except DatabaseConnectionError as err:
            raise RepositoryError(str(err)) from err
        except Error as err:
            raise RepositoryError(f'MySQL error {err.errno}: {err.msg}') from err

    def import_batch_file(self, path):
        ext = os.path.splitext(path)[1].lower()
        rows = []
        if ext == '.csv':
            with open(path, 'r', encoding='utf-8-sig') as f:
                all_rows = list(csv.reader(f))
                rows = all_rows[1:] if len(all_rows) > 1 else []
        elif ext == '.xlsx':
            try:
                import openpyxl
            except ImportError as err:
                raise ValidationError('openpyxl is not installed. Run: pip install openpyxl') from err
            wb = openpyxl.load_workbook(path, data_only=True)
            all_rows = list(wb.active.iter_rows(values_only=True))
            rows = all_rows[1:] if len(all_rows) > 1 else []
        else:
            raise ValidationError('Unsupported file type. Select .xlsx or .csv.')

        imported = []
        for row in rows:
            if not row or not row[0]:
                continue
            p_date_raw = str(row[5]).strip()[:10] if len(row) > 5 and row[5] else dt.date.today().strftime('%Y-%m-%d')
            shelf_life = int(row[6]) if len(row) > 6 and row[6] not in (None, '') else 7
            if len(row) > 7 and row[7]:
                exp_date_raw = str(row[7]).strip()[:10]
            else:
                p_dt = dt.datetime.strptime(p_date_raw, '%Y-%m-%d').date()
                exp_date_raw = (p_dt + dt.timedelta(days=shelf_life)).strftime('%Y-%m-%d')

            unit_price = 10.0
            if len(row) > 9 and row[9] not in (None, ''):
                try:
                    unit_price = float(row[9])
                except ValueError:
                    unit_price = 10.0

            item = {
                'name': str(row[0]).strip(),
                'category': normalize_category_name(row[1] if len(row) > 1 else 'Seasonings'),
                'qty': float(row[2]) if len(row) > 2 and row[2] not in (None, '') else 1.0,
                'unit': normalize_unit(row[3] if len(row) > 3 else 'kg'),
                'min_stock': float(row[4]) if len(row) > 4 and row[4] not in (None, '') else 5.0,
                'purchase_date': p_date_raw,
                'shelf_life': shelf_life,
                'expiry_date': exp_date_raw,
                'supplier': str(row[8]).strip() if len(row) > 8 and row[8] else 'Default Supplier',
                'unit_price': unit_price,
            }
            res = self.record_wholesale_entry(item)
            item.update(res)
            imported.append(item)
        return imported
