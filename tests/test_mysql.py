import os
import tkinter as tk
import unittest
from dataclasses import replace
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4


@unittest.skipUnless(os.getenv('RUN_MYSQL_TESTS') == '1', 'Set RUN_MYSQL_TESTS=1 for an isolated MySQL schema.')
class MySQLTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from config.settings import Settings
        from database.connection import Database
        from repositories.category_repository import CategoryRepository
        from scripts.init_database import initialize

        name = f'restaurant_inventory_test_{uuid4().hex}'
        cls.settings = replace(Settings.load(), database=name)
        created, cls.counts = initialize(cls.settings)
        if not created:
            raise RuntimeError('The generated test database already exists.')
        cls.db = Database(cls.settings)
        cls.categories = CategoryRepository(cls.db)
        cls.addClassCleanup(cls.drop_test_database)

    @classmethod
    def drop_test_database(cls):
        with cls.db.cursor(use_database=False) as cursor:
            cursor.execute(f'DROP DATABASE `{cls.settings.database}`')

    def scalar(self, sql, params=()):
        with self.db.cursor() as cursor:
            cursor.execute(sql, params)
            return next(iter(cursor.fetchone().values()))

    def assert_rejected(self, sql, params, errno):
        from mysql.connector import Error

        with self.assertRaises(Error) as error, self.db.cursor(write=True) as cursor:
            cursor.execute(sql, params)
        self.assertEqual(error.exception.errno, errno)

    def test_schema_seed_and_read_only_reinitialization(self):
        from scripts.init_database import initialize

        self.assertEqual(self.counts, {'categories': 4, 'ingredients': 6, 'suppliers': 4,
                                       'supplier_ingredients': 5, 'purchases': 5, 'inventory_batches': 5})
        before = self.scalar('SELECT MIN(expiry_date) FROM purchases')
        self.assertEqual(initialize(self.settings), (False, self.counts))
        self.assertEqual(self.scalar('SELECT MIN(expiry_date) FROM purchases'), before)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM ingredients i LEFT JOIN supplier_ingredients s '
                                       'ON s.ingredient_id = i.ingredient_id WHERE s.supplier_ingredient_id IS NULL'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM suppliers s WHERE NOT EXISTS (SELECT 1 FROM '
                                       'supplier_ingredients si JOIN purchases p USING (supplier_ingredient_id) '
                                       'WHERE si.supplier_id = s.supplier_id)'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM inventory_batches WHERE remaining_quantity = 0'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM purchases WHERE expiry_date < CURRENT_DATE()'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM purchases WHERE expiry_date '
                                       'BETWEEN CURRENT_DATE() AND CURRENT_DATE() + INTERVAL 3 DAY'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM purchases WHERE expiry_date > CURRENT_DATE() + INTERVAL 3 DAY'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM (SELECT ingredient_id FROM supplier_ingredients '
                                       'GROUP BY ingredient_id HAVING COUNT(*) > 1) suppliers_per_ingredient'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM (SELECT si.ingredient_id FROM inventory_batches b '
                                       'JOIN purchases p USING (purchase_id) JOIN supplier_ingredients si '
                                       'USING (supplier_ingredient_id) GROUP BY si.ingredient_id '
                                       'HAVING COUNT(*) > 1) batches_per_ingredient'), 0)
        self.assertGreater(self.scalar('SELECT COUNT(*) FROM ingredients i WHERE NOT EXISTS (SELECT 1 '
                                       'FROM supplier_ingredients si JOIN purchases p USING (supplier_ingredient_id) '
                                       'JOIN inventory_batches b USING (purchase_id) '
                                       'WHERE si.ingredient_id = i.ingredient_id)'), 0)

    def test_operator_queries_return_seed_results(self):
        from scripts.init_database import SQL_DIRECTORY

        sql = (SQL_DIRECTORY / 'queries' / 'operators.sql').read_text(encoding='utf-8')
        with self.db.cursor() as cursor:
            cursor.execute(sql)
            self.assertEqual([row['ingredient_name'] for row in cursor.fetchall()],
                             ['Tomatoes', 'Basil', 'Rice', 'Mint', 'White Pepper'])
            self.assertTrue(cursor.nextset())
            self.assertEqual([row['purchase_reference'] for row in cursor.fetchall()], ['DEMO-002'])
            self.assertTrue(cursor.nextset())
            self.assertEqual([row['ingredient_name'] for row in cursor.fetchall()], ['Milk', 'Mint'])
            self.assertIsNone(cursor.nextset())

    def test_category_crud_and_duplicate_names(self):
        from repositories.base_repository import DuplicateRecordError

        category_id = self.categories.create('  Test 100% Category  ', 'Test description')
        self.addCleanup(self.remove_category, category_id)
        self.assertEqual(self.categories.get(category_id)['category_name'], 'Test 100% Category')
        self.assertEqual([row['category_id'] for row in self.categories.list('100%')], [category_id])
        self.assertEqual(self.categories.list("%' OR 1=1 --"), [])
        with self.assertRaises(DuplicateRecordError):
            self.categories.create('test 100% category', '')
        with self.assertRaises(DuplicateRecordError):
            self.categories.update(category_id, 'Produce', '')
        self.categories.update(category_id, 'Renamed Test Category', '')
        self.categories.update(category_id, 'Renamed Test Category', '')
        self.assertIsNone(self.categories.get(category_id)['description'])
        self.categories.delete(category_id)
        self.assertIsNone(self.categories.get(category_id))

    def remove_category(self, category_id):
        if self.categories.get(category_id):
            self.categories.delete(category_id)

    def test_referenced_category_delete_is_rejected(self):
        from repositories.base_repository import ReferencedRecordError

        category_id = self.categories.list('Produce')[0]['category_id']
        with self.assertRaises(ReferencedRecordError):
            self.categories.delete(category_id)
        self.assertIsNotNone(self.categories.get(category_id))

    def test_numeric_and_foreign_key_constraints(self):
        self.assert_rejected('UPDATE inventory_batches SET remaining_quantity = -1 WHERE batch_id = 1', (), 3819)
        self.assert_rejected('UPDATE purchases SET purchased_quantity = 0 WHERE purchase_id = 1', (), 3819)
        self.assert_rejected('UPDATE supplier_ingredients SET quoted_unit_price = -1 WHERE supplier_ingredient_id = 1', (), 3819)
        self.assert_rejected('UPDATE ingredients SET category_id = 999999 WHERE ingredient_id = 1', (), 1452)

    def test_purchase_creates_exactly_one_batch_and_rolls_back_atomically(self):
        from mysql.connector import Error

        class RollbackProbe(Exception):
            pass

        with self.assertRaises(RollbackProbe), self.db.cursor(write=True) as cursor:
            cursor.execute('INSERT INTO purchases (purchase_reference, supplier_ingredient_id, purchase_date, '
                           'purchased_quantity, actual_unit_price) VALUES (%s, %s, CURRENT_DATE(), %s, %s)',
                           ('TEST-RECEIPT', 1, Decimal('4.125'), Decimal('2.25')))
            purchase_id = cursor.lastrowid
            cursor.execute('SELECT remaining_quantity FROM inventory_batches WHERE purchase_id = %s', (purchase_id,))
            self.assertEqual(cursor.fetchall(), [{'remaining_quantity': Decimal('4.125')}])
            with self.assertRaises(Error) as error:
                cursor.execute('INSERT INTO inventory_batches (purchase_id, remaining_quantity) VALUES (%s, %s)',
                               (purchase_id, Decimal('4.125')))
            self.assertEqual(error.exception.errno, 1062)
            raise RollbackProbe
        self.assertEqual(self.scalar('SELECT COUNT(*) FROM purchases WHERE purchase_reference = %s', ('TEST-RECEIPT',)), 0)
        self.assertEqual(self.scalar('SELECT COUNT(*) FROM inventory_batches WHERE purchase_id = %s', (purchase_id,)), 0)

    def test_categories_forms_operate_on_mysql(self):
        from app import create_application
        from ui.components.form_dialog import FormDialog

        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f'Tk display unavailable: {error}')
        self.addCleanup(root.destroy)
        window = create_application(root, self.categories)
        root.after(80, root.quit)
        root.mainloop()
        window.navigation['Categories'].invoke()
        root.update()
        page = window.current_page
        self.assertEqual(len(page.table.tree.get_children()), 4)
        self.assertEqual(window.status_bar.cget('text'), '4 categories shown.')

        def active_dialog():
            root.update()
            return next(item for item in page.winfo_children() if isinstance(item, FormDialog))

        def select(category_id):
            page.table.tree.selection_set(str(category_id))
            root.update()

        page.add_button.invoke()
        dialog = active_dialog()
        dialog.submit()
        self.assertIn('required', dialog.error.get())
        dialog.variables['category_name'].set('Produce')
        dialog.submit()
        self.assertIn('already exists', dialog.error.get())
        dialog.variables['category_name'].set('GUI Test Category')
        dialog.variables['description'].set('Search term from the single form')
        dialog.submit()
        self.assertIn('Category added.', window.status_bar.cget('text'))
        category_id = self.categories.list('GUI Test Category')[0]['category_id']
        self.addCleanup(self.remove_category, category_id)

        page.search.set('Search term from the single form')
        page.refresh()
        self.assertEqual(page.table.tree.get_children(), (str(category_id),))
        select(category_id)
        page.selection_buttons[0].invoke()
        dialog = active_dialog()
        self.assertEqual(dialog.title(), 'View Category')
        self.assertEqual(dialog.variables['category_name'].get(), 'GUI Test Category')
        dialog.destroy()
        page.selection_buttons[1].invoke()
        dialog = active_dialog()
        dialog.variables['category_name'].set('GUI Category Renamed')
        dialog.submit()
        self.assertEqual(self.categories.get(category_id)['category_name'], 'GUI Category Renamed')

        select(category_id)
        with patch('ui.pages.categories_page.messagebox.askyesno', return_value=False):
            page.selection_buttons[2].invoke()
        self.assertIsNotNone(self.categories.get(category_id))
        with patch('ui.pages.categories_page.messagebox.askyesno', return_value=True):
            page.selection_buttons[2].invoke()
            self.assertIsNone(self.categories.get(category_id))
            page.clear_search()
            select(1)
            page.selection_buttons[2].invoke()
        self.assertIn('assigned to one or more ingredients', window.status_bar.cget('text'))
        self.assertIsNotNone(self.categories.get(1))
