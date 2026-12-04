import tkinter as tk
from tkinter import messagebox, ttk

from repositories.base_repository import RepositoryError
from ui.components.data_table import DataTable
from ui.components.form_dialog import FormDialog
from ui.theme import SPACING

COLUMNS = (
    ('supplier_ingredient_id', 'ID', 60),
    ('supplier_name', 'Supplier', 190),
    ('ingredient_name', 'Ingredient', 170),
    ('unit', 'Unit', 60),
    ('quoted_unit_price', 'Quoted Price (CNY)', 140),
)
ADD_FIELDS = (
    ('supplier_name', 'Exact Supplier Name *'),
    ('ingredient_name', 'Exact Ingredient Name *'),
    ('quoted_unit_price', 'Quoted Unit Price (CNY) *'),
)
EDIT_FIELDS = (('quoted_unit_price', 'Quoted Unit Price (CNY) *'),)


class SupplierCatalogPage(ttk.Frame):
    def __init__(self, parent, service, status):
        super().__init__(parent)
        self.service = service
        self.status = status
        self.search = tk.StringVar(self)

        filters = ttk.Frame(self)
        filters.pack(fill='x', pady=(0, SPACING))
        ttk.Label(filters, text='Search supplier or ingredient').pack(side='left', padx=(0, SPACING))
        entry = ttk.Entry(filters, textvariable=self.search, width=28)
        entry.pack(side='left', fill='x', expand=True)
        entry.bind('<Return>', lambda _e: self.refresh())
        ttk.Button(filters, text='Search', command=self.refresh).pack(side='left', padx=SPACING)
        ttk.Button(filters, text='Clear', command=self.clear_search).pack(side='left')

        toolbar = ttk.Frame(self)
        toolbar.pack(fill='x', pady=(0, SPACING))
        ttk.Button(toolbar, text='Add', style='Primary.TButton', command=self.add).pack(side='left', padx=(0, SPACING))
        self.selection_buttons = []
        for label, cmd in (('View', self.view), ('Edit Price', self.edit), ('Delete', self.delete)):
            btn = ttk.Button(toolbar, text=label, command=cmd, state='disabled')
            btn.pack(side='left', padx=(0, SPACING))
            self.selection_buttons.append(btn)
        ttk.Button(toolbar, text='Refresh', command=self.refresh).pack(side='right')

        self.table = DataTable(self, COLUMNS, key='supplier_ingredient_id')
        self.table.pack(fill='both', expand=True)
        self.table.tree.bind('<<TreeviewSelect>>', self.update_actions)
        self.table.tree.bind('<Double-1>', lambda _e: self.view())
        self.refresh()

    def clear_search(self):
        self.search.set('')
        self.refresh()

    def update_actions(self, _e=None):
        state = ['!disabled'] if self.table.selected_key() else ['disabled']
        for btn in self.selection_buttons:
            btn.state(state)

    def refresh(self, success_message=''):
        try:
            records = self.service.list_catalog(self.search.get())
        except RepositoryError as err:
            self.table.set_rows([])
            self.update_actions()
            self.status(str(err), error=True)
            return
        self.table.set_rows(records)
        self.update_actions()
        msg = f'{len(records)} catalog item(s) shown.'
        self.status(f'{success_message} {msg}'.strip())

    def _selected(self):
        key = self.table.selected_key()
        if not key:
            return None
        try:
            return self.service.get_catalog_item(int(key))
        except RepositoryError as err:
            self.status(str(err), error=True)
            return None

    def view(self):
        rec = self._selected()
        if rec:
            FormDialog(self, 'View Catalog Quote', (('supplier_ingredient_id', 'ID'), *ADD_FIELDS), values=rec)

    def add(self):
        def save(vals):
            self.service.create_catalog_item(vals['supplier_name'], vals['ingredient_name'], vals['quoted_unit_price'])
            self.refresh('Catalog item added.')

        FormDialog(self, 'Add Catalog Quote', ADD_FIELDS, values={'quoted_unit_price': '10.00'},
                   on_save=save, on_error=self.status)

    def edit(self):
        rec = self._selected()
        if not rec:
            return

        def save(vals):
            self.service.update_catalog_price(rec['supplier_ingredient_id'], vals['quoted_unit_price'])
            self.refresh('Quote updated.')

        FormDialog(self, f"Edit Price ({rec['supplier_name']} - {rec['ingredient_name']})",
                   EDIT_FIELDS, values=rec, on_save=save, on_error=self.status)

    def delete(self):
        rec = self._selected()
        if not rec:
            return
        if not messagebox.askyesno('Delete Quote', f"Remove quote #{rec['supplier_ingredient_id']}?", parent=self):
            return
        try:
            self.service.delete_catalog_item(rec['supplier_ingredient_id'])
        except RepositoryError as err:
            self.status(str(err), error=True)
            return
        self.refresh('Catalog item deleted.')