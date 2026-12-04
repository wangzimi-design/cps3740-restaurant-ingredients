import datetime as dt

from mysql.connector import Error

from database.connection import DatabaseConnectionError
from repositories.base_repository import RecordNotFoundError, RepositoryError, ValidationError


class InventoryService:
    def __init__(self, database):
        self.database = database

    def list_batches(self, category_filter='ALL', alert_filter='ALL', search='', sort_by='purchase_date_desc'):
        try:
            with self.database.cursor() as cur:
                cur.execute(
                    'SELECT b.batch_id, p.purchase_id, p.purchase_reference, i.ingredient_id, '
                    'i.ingredient_name, c.category_name, b.remaining_quantity, i.unit, i.reorder_level, '
                    'p.purchase_date, p.expiry_date, p.actual_unit_price, s.supplier_name '
                    'FROM inventory_batches b '
                    'JOIN purchases p ON p.purchase_id = b.purchase_id '
                    'JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id '
                    'JOIN ingredients i ON i.ingredient_id = si.ingredient_id '
                    'JOIN categories c ON c.category_id = i.category_id '
                    'JOIN suppliers s ON s.supplier_id = si.supplier_id'
                )
                rows = cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

        today = dt.date.today()
        kw = search.strip().lower()
        enriched = []
        for r in rows:
            qty = float(r['remaining_quantity'])
            reorder = float(r['reorder_level'])
            p_date = r['purchase_date']
            exp_date = r['expiry_date']
            shelf_life = (exp_date - p_date).days if (exp_date and p_date) else '-'
            is_low = qty <= reorder
            is_expired = False
            is_expiring = False
            exp_label = ''

            if exp_date is not None:
                days_left = (exp_date - today).days
                if days_left < 0:
                    is_expired = True
                    is_expiring = True
                    exp_label = f'Expired {-days_left}d'
                elif days_left == 0:
                    is_expiring = True
                    exp_label = 'Exp Today'
                elif days_left <= 3:
                    is_expiring = True
                    exp_label = f'Exp in {days_left}d'

            if is_expired:
                status, tag = exp_label, 'expired'
            elif is_expiring and is_low:
                status, tag = f'{exp_label} & Low', 'expiring'
            elif is_expiring:
                status, tag = exp_label, 'expiring'
            elif is_low:
                status, tag = 'Low Stock', 'low'
            else:
                status, tag = 'Fresh & OK', 'normal'

            item = {
                'batch_id': r['batch_id'],
                'purchase_id': r['purchase_id'],
                'purchase_reference': r['purchase_reference'],
                'ingredient_id': r['ingredient_id'],
                'ingredient_name': r['ingredient_name'],
                'category_name': r['category_name'],
                'remaining_quantity': qty,
                'unit': r['unit'],
                'reorder_level': reorder,
                'purchase_date': str(p_date),
                'shelf_life': shelf_life,
                'expiry_date': str(exp_date) if exp_date else 'N/A',
                'actual_unit_price': float(r['actual_unit_price']),
                'supplier_name': r['supplier_name'],
                'is_expiring': is_expiring,
                'is_low': is_low,
                'status': status,
                'tag': tag,
            }

            if category_filter != 'ALL' and item['category_name'] != category_filter:
                continue
            if alert_filter == 'EXPIRED' and not item['is_expiring']:
                continue
            if alert_filter == 'LOW_STOCK' and not item['is_low']:
                continue
            if kw:
                haystack = f"{item['ingredient_name']} {item['category_name']} {item['supplier_name']} {item['purchase_reference']}".lower()
                if kw not in haystack:
                    continue
            enriched.append(item)

        if sort_by == 'purchase_date_desc':
            enriched.sort(key=lambda x: (x['purchase_date'], x['batch_id']), reverse=True)
        elif sort_by == 'purchase_date_asc':
            enriched.sort(key=lambda x: (x['purchase_date'], x['batch_id']), reverse=False)
        elif sort_by == 'qty_asc':
            enriched.sort(key=lambda x: x['remaining_quantity'], reverse=False)
        elif sort_by == 'qty_desc':
            enriched.sort(key=lambda x: x['remaining_quantity'], reverse=True)
        elif sort_by == 'expiry_asc':
            enriched.sort(key=lambda x: (x['expiry_date'] == 'N/A', x['expiry_date']), reverse=False)
        else:
            enriched.sort(key=lambda x: x['batch_id'], reverse=True)

        return enriched

    def get_summary_counts(self):
        all_rows = self.list_batches()
        return {
            'total_batches': len(all_rows),
            'expiring_count': sum(1 for r in all_rows if r['is_expiring']),
            'low_stock_count': sum(1 for r in all_rows if r['is_low']),
        }

    def consume_batch(self, batch_id, amount):
        try:
            qty = float(amount)
            if qty <= 0:
                raise ValueError
        except ValueError as err:
            raise ValidationError('Usage quantity must be positive.') from err
        try:
            with self.database.cursor(write=True) as cur:
                cur.execute('SELECT remaining_quantity FROM inventory_batches WHERE batch_id = %s FOR UPDATE', (batch_id,))
                row = cur.fetchone()
                if not row:
                    raise RecordNotFoundError('Batch not found.')
                current = float(row['remaining_quantity'])
                if qty > current:
                    raise ValidationError(f'Cannot deduct {qty}; only {current} remaining.')
                cur.execute(
                    'UPDATE inventory_batches SET remaining_quantity = remaining_quantity - %s WHERE batch_id = %s',
                    (qty, batch_id),
                )
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def delete_batch(self, batch_id):
        try:
            with self.database.cursor(write=True) as cur:
                cur.execute('SELECT purchase_id FROM inventory_batches WHERE batch_id = %s', (batch_id,))
                row = cur.fetchone()
                if not row:
                    raise RecordNotFoundError('Batch not found.')
                cur.execute('DELETE FROM inventory_batches WHERE batch_id = %s', (batch_id,))
                cur.execute('DELETE FROM purchases WHERE purchase_id = %s', (row['purchase_id'],))
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def get_inventory_report(self):
        return self.list_batches(sort_by='expiry_asc')

    def get_procurement_report(self):
        try:
            with self.database.cursor() as cur:
                cur.execute(
                    'SELECT p.purchase_id, p.purchase_reference, p.purchase_date, s.supplier_name, '
                    'c.category_name, i.ingredient_name, p.purchased_quantity, i.unit, '
                    'p.actual_unit_price, ROUND(p.purchased_quantity * p.actual_unit_price, 2) AS line_total_cny, '
                    'p.expiry_date '
                    'FROM purchases p '
                    'JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id '
                    'JOIN suppliers s ON s.supplier_id = si.supplier_id '
                    'JOIN ingredients i ON i.ingredient_id = si.ingredient_id '
                    'JOIN categories c ON c.category_id = i.category_id '
                    'ORDER BY p.purchase_date DESC, p.purchase_id DESC'
                )
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err

    def run_select_query(self, sql):
        clean = sql.strip().rstrip(';')
        if not clean.upper().startswith('SELECT'):
            raise ValidationError('Only read-only SELECT queries can be run from this panel.')
        try:
            with self.database.cursor() as cur:
                cur.execute(clean)
                return cur.fetchall()
        except (DatabaseConnectionError, Error) as err:
            raise RepositoryError(str(err)) from err