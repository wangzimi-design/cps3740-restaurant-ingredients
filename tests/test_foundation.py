import tkinter as tk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class SettingsTests(unittest.TestCase):
    def test_environment_overrides_local_file(self):
        from config.settings import Settings

        with TemporaryDirectory() as directory:
            path = Path(directory) / '.env'
            path.write_text('DB_HOST=local\nDB_PORT=3307\nDB_PASSWORD= a#b=c \n', encoding='utf-8')
            settings = Settings.load(path, {'DB_HOST': 'override'})
        self.assertEqual((settings.host, settings.port, settings.password), ('override', 3307, ' a#b=c '))
        self.assertNotIn(settings.password, repr(settings))

    def test_invalid_port_and_database_name_are_rejected(self):
        from config.settings import ConfigurationError, Settings

        for environment in ({'DB_PORT': '0'}, {'DB_PORT': 'number'}, {'DB_NAME': 'value`unsafe'}):
            with self.subTest(environment=environment), self.assertRaises(ConfigurationError):
                Settings.load(Path('file-that-does-not-exist.env'), environment)


class CategoriesValidationTests(unittest.TestCase):
    def test_category_name_is_required_and_limited(self):
        from repositories.category_repository import CategoryRepository
        from repositories.base_repository import ValidationError

        repo = CategoryRepository(None)
        for name in ('  ', 'x' * 81):
            with self.subTest(name=name), self.assertRaises(ValidationError):
                repo.create(name, '')


class GuiTests(unittest.TestCase):
    def test_startup_and_all_navigation_buttons(self):
        from app import create_application

        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f'Tk display unavailable: {error}')
        self.addCleanup(root.destroy)
        window = create_application(root)
        root.update()
        self.assertTrue(root.winfo_ismapped())
        self.assertEqual(window.page_title.get(), 'Dashboard')
        titles = ('Dashboard', 'Categories', 'Ingredients', 'Suppliers', 'Supplier Catalog',
                  'Purchases', 'Inventory', 'SQL Queries', 'Reports')
        self.assertEqual(tuple(window.navigation), titles)
        # Supply a configuration error to exercise the offline page without reaching MySQL.
        from repositories.base_repository import RepositoryError

        class OfflineCategories:
            def list(self, search=''):
                raise RepositoryError('Database offline for navigation test.')

        window.category_repository = OfflineCategories()
        for title in titles:
            window.navigation[title].invoke()
            root.update()
            self.assertEqual(window.page_title.get(), title)
            self.assertTrue(window.current_page.winfo_ismapped())
        root.geometry('850x540')
        root.update()
        self.assertEqual(root.winfo_width(), 850)
