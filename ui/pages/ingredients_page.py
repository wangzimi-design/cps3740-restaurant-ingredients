import tkinter as tk
from tkinter import messagebox, ttk

from repositories.base_repository import RepositoryError
from ui.components.data_table import DataTable
from ui.components.form_dialog import FormDialog
from ui.theme import SPACING

COLUMNS = (
    ('ingredient_id', 'ID', 60),
    ('ingredient_name', 'Ingredient Name', 175),
    ('category_name', 'Category', 120),
    ('unit', 'Unit', 60),
    ('reorder_level', 'Min Stock', 95),
    ('description', 'Description', 220),
)
FIELDS = (
    ('ingredient_name', 'Ingredient Name *'),
    ('category_name', 'Category (e.g. Meats, Vegetables, Fruits, Seasonings) *'),
    ('unit', 'Unit (kg, g, L, ml, pcs) *'),
    ('reorder_level', 'Min Stock / Reorder Level *'),
    ('description', 'Description'),
)


class IngredientsPage(ttk.Frame):
    def __init__(self, parent, service, status):
        super().__init__(parent)
        self.service = service
        self.status = status
        self.search = tk.StringVar(self)

        filters = ttk.Frame(self)
        filters.pack(fill='x', pady=(0, SPACING))
        ttk.Label(filters, text='Search ingredient or category').pack(side='left', padx=(0, SPACING))
        entry = ttk.Entry(filters, textvariable=self.search, width=28)
        entry.pack(side='left', fill='x', expand=True)
        entry.bind('<Return>', lambda _e: self.refresh())
        ttk.Button(filters, text='Search', command=self.refresh).pack(side='left', padx=SPACING)
        ttk.Button(filters, text='Clear', command=self.clear_search).pack(side='left')

        toolbar = ttk.Frame(self)
        toolbar.pack(fill='x', pady=(0, SPACING))
        self.add_button = ttk.Button(toolbar, text='Add', style='Primary.TButton', command=self.add)
        self.add_button.pack(side='left', padx=(0, SPACING))
        self.selection_buttons = []
        for label, cmd in (('View', self.view), ('Edit', self.edit), ('Delete', self.delete)):
            btn = ttk.Button(toolbar, text=label, command=cmd, state='disabled')
            btn.pack(side='left', padx=(0, SPACING))
            self.selection_buttons.append(btn)
        ttk.Button(toolbar, text='Refresh', command=self.refresh).pack(side='right')

        self.table = DataTable(self, COLUMNS, key='ingredient_id')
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
            records = self.service.list_ingredients(self.search.get())
        except RepositoryError as err:
            self.table.set_rows([])
            self.update_actions()
            self.status(str(err), error=True)
            return
        self.table.set_rows(records)
        self.update_actions()
        msg = f'{len(records)} ingredient(s) shown.'
        self.status(f'{success_message} {msg}'.strip())

    def _selected(self):
        key = self.table.selected_key()
        if not key:
            return None
        try:
            return self.service.get_ingredient(int(key))
        except RepositoryError as err:
            self.status(str(err), error=True)
            return None

    def view(self):
        rec = self._selected()
        if rec:
            FormDialog(self, 'View Ingredient', (('ingredient_id', 'ID'), *FIELDS), values=rec)

    def add(self):
        def save(vals):
            self.service.create_ingredient(
                vals['ingredient_name'], vals['category_name'], vals['unit'],
                vals['reorder_level'], vals['description']
            )
            self.refresh('Ingredient added.')

        FormDialog(self, 'Add Ingredient', FIELDS, values={'unit': 'kg', 'reorder_level': '5'},
                   on_save=save, on_error=self.status)

    def edit(self):
        rec = self._selected()
        if not rec:
            return

        def save(vals):
            self.service.update_ingredient(
                rec['ingredient_id'], vals['ingredient_name'], vals['category_name'],
                vals['unit'], vals['reorder_level'], vals['description']
            )
            self.refresh('Ingredient updated.')

        FormDialog(self, 'Edit Ingredient', FIELDS, values=rec, on_save=save, on_error=self.status)

    def delete(self):
        rec = self._selected()
        if not rec:
            return
        if not messagebox.askyesno('Delete Ingredient', f"Delete '{rec['ingredient_name']}'?", parent=self):
            return
        try:
            self.service.delete_ingredient(rec['ingredient_id'])
        except RepositoryError as err:
            self.status(str(err), error=True)
            return
        self.refresh('Ingredient deleted.')