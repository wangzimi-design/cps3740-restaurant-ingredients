import tkinter as tk
from tkinter import ttk

from config.settings import ConfigurationError, Settings
from database.connection import Database, DatabaseConnectionError
from services.inventory_service import InventoryService
from services.procurement_service import ProcurementService
from ui.components.status_bar import StatusBar
from ui.pages.categories_page import CategoriesPage
from ui.pages.dashboard_page import DashboardPage
from ui.pages.ingredients_page import IngredientsPage
from ui.pages.inventory_page import InventoryPage
from ui.pages.purchases_page import PurchasesPage
from ui.pages.queries_page import QueriesPage
from ui.pages.reports_page import ReportsPage
from ui.pages.supplier_catalog_page import SupplierCatalogPage
from ui.pages.suppliers_page import SuppliersPage
from ui.theme import PAGE_PAD, SPACING, apply_theme

APPLICATION_TITLE = 'Restaurant Ingredient Inventory and Procurement Management System'


class _OfflineDatabase:
    def __init__(self, message):
        self.message = message

    def cursor(self, **_kwargs):
        raise DatabaseConnectionError(self.message)


class MainWindow:
    def __init__(self, root, category_repository, configuration_error=''):
        self.root = root
        self.category_repository = category_repository
        self.configuration_error = configuration_error

        db = getattr(category_repository, 'database', None)
        if db is None:
            try:
                db = Database(Settings.load())
            except ConfigurationError as error:
                db = _OfflineDatabase(str(error))
        self.procurement_service = ProcurementService(db)
        self.inventory_service = InventoryService(db)

        root.title(APPLICATION_TITLE)
        root.geometry('1280x800')
        root.minsize(820, 520)
        apply_theme(root)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        sidebar = ttk.Frame(root, style='Sidebar.TFrame', padding=(SPACING, SPACING * 2))
        sidebar.grid(row=0, column=0, rowspan=2, sticky='nsew')
        ttk.Label(sidebar, text='🌿 FreshPantry\nRestaurant Inventory', style='Brand.TLabel').pack(
            fill='x', pady=(0, SPACING * 2)
        )

        header = ttk.Frame(root, padding=(PAGE_PAD, PAGE_PAD, PAGE_PAD, SPACING))
        header.grid(row=0, column=1, sticky='ew')
        ttk.Label(header, text='Kitchen Freshness, Inventory & Procurement', style='Header.TLabel').pack(anchor='w')
        self.page_title = tk.StringVar(root)
        ttk.Label(header, textvariable=self.page_title, style='Title.TLabel').pack(anchor='w')

        self.body = ttk.Frame(root, padding=(PAGE_PAD, SPACING, PAGE_PAD, PAGE_PAD))
        self.body.grid(row=1, column=1, sticky='nsew')
        self.status_bar = StatusBar(root)
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky='ew')

        self.pages = {
            'Dashboard': lambda parent: DashboardPage(parent, self.show_page, self.inventory_service, self.status_bar.show),
            'Categories': lambda parent: CategoriesPage(parent, self.category_repository, self.status_bar.show,
                                                        self.configuration_error),
            'Ingredients': lambda parent: IngredientsPage(parent, self.procurement_service, self.status_bar.show),
            'Suppliers': lambda parent: SuppliersPage(parent, self.procurement_service, self.status_bar.show),
            'Supplier Catalog': lambda parent: SupplierCatalogPage(parent, self.procurement_service, self.status_bar.show),
            'Purchases': lambda parent: PurchasesPage(parent, self.procurement_service, self.inventory_service, self.status_bar.show),
            'Inventory': lambda parent: InventoryPage(parent, self.inventory_service, self.status_bar.show),
            'SQL Queries': lambda parent: QueriesPage(parent, self.inventory_service, self.status_bar.show),
            'Reports': lambda parent: ReportsPage(parent, self.inventory_service, self.status_bar.show),
        }
        self.navigation = {}
        self.current_page = None
        for title in self.pages:
            button = ttk.Button(sidebar, text=title, style='Nav.TButton',
                                command=lambda page_title=title: self.show_page(page_title))
            button.pack(fill='x', pady=2)
            self.navigation[title] = button
        self.show_page('Dashboard')

    def show_page(self, title):
        if self.current_page is not None:
            self.current_page.destroy()
        self.status_bar.show('Ready.')
        self.current_page = self.pages[title](self.body)
        self.current_page.pack(fill='both', expand=True)
        self.page_title.set(title)
        for name, button in self.navigation.items():
            button.configure(style='SelectedNav.TButton' if name == title else 'Nav.TButton')