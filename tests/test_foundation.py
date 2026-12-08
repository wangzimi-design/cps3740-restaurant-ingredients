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
        from unittest.mock import patch
        from app import FreshKitchenMySQLApp

        try:
            # 模拟避免测试时强制连接真实 MySQL
            with patch.object(FreshKitchenMySQLApp, "_reload_mysql_data", return_value=None):
                app = FreshKitchenMySQLApp()
        except tk.TclError as error:
            self.skipTest(f'Tk display unavailable: {error}')

        self.addCleanup(app.destroy)
        app.update()
        self.assertTrue(app.winfo_ismapped())

        # 验证定稿的 7 个导航页面入口完整性
        expected_nav_keys = ('entry', 'Meats', 'Vegetables', 'Fruits', 'Seasonings', 'expired', 'low_stock')
        for key in expected_nav_keys:
            self.assertIn(key, app.nav_widgets)
            app._switch_page(key)
            app.update()
            self.assertEqual(app.current_page_key, key)

        app.geometry('1200x760')
        app.update()
        self.assertEqual(app.winfo_width(), 1200)
