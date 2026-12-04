import tkinter as tk
from tkinter import messagebox, ttk

from repositories.base_repository import RecordNotFoundError, RepositoryError
from ui.components.data_table import DataTable
from ui.components.form_dialog import FormDialog
from ui.theme import SPACING

COLUMNS = (('category_id', 'ID', 75), ('category_name', 'Category Name', 175),
           ('description', 'Description', 340))
FIELDS = (('category_name', 'Category name (required)'), ('description', 'Description'))


class CategoriesPage(ttk.Frame):
    def __init__(self, parent, repository, status, configuration_error=''):
        super().__init__(parent)
        self.repository = repository
        self.status = status
        self.configuration_error = configuration_error
        self.search = tk.StringVar(self)

        filters = ttk.Frame(self)
        filters.pack(fill='x', pady=(0, SPACING))
        ttk.Label(filters, text='Name or description').pack(side='left', padx=(0, SPACING))
        entry = ttk.Entry(filters, textvariable=self.search, width=25)
        entry.pack(side='left', fill='x', expand=True)
        entry.bind('<Return>', lambda event: self.refresh())
        ttk.Button(filters, text='Search', command=self.refresh).pack(side='left', padx=SPACING)
        ttk.Button(filters, text='Clear', command=self.clear_search).pack(side='left')

        toolbar = ttk.Frame(self)
        toolbar.pack(fill='x', pady=(0, SPACING))
        self.add_button = ttk.Button(toolbar, text='Add', style='Primary.TButton', command=self.add)
        self.add_button.pack(side='left', padx=(0, SPACING))
        self.selection_buttons = []
        for label, command in (('View', self.view), ('Edit', self.edit), ('Delete', self.delete)):
            button = ttk.Button(toolbar, text=label, command=command, state='disabled')
            button.pack(side='left', padx=(0, SPACING))
            self.selection_buttons.append(button)
        ttk.Button(toolbar, text='Refresh', command=self.refresh).pack(side='right')

        self.table = DataTable(self, COLUMNS, key='category_id')
        self.table.pack(fill='both', expand=True)
        self.table.tree.bind('<<TreeviewSelect>>', self.update_actions)
        self.table.tree.bind('<Return>', lambda event: self.view())
        self.table.tree.bind('<Double-1>', self.view_clicked_row)
        self.refresh()

    def clear_search(self):
        self.search.set('')
        self.refresh()

    def update_actions(self, event=None):
        state = ['!disabled'] if self.table.selected_key() else ['disabled']
        for button in self.selection_buttons:
            button.state(state)

    def refresh(self, success_message=''):
        try:
            if self.repository is None:
                raise RepositoryError(self.configuration_error or 'Database configuration is unavailable.')
            records = self.repository.list(self.search.get())
        except RepositoryError as error:
            self.table.set_rows([])
            self.update_actions()
            self.add_button.state(['disabled'])
            message = f'{success_message} Refresh failed. {error}' if success_message else str(error)
            self.status(message, error=True)
            return
        self.add_button.state(['!disabled'])
        self.table.set_rows(records)
        self.update_actions()
        count = f'{len(records)} categor{"y" if len(records) == 1 else "ies"} shown.'
        self.status(f'{success_message} {count}'.strip())

    def selected_record(self):
        key = self.table.selected_key()
        if key is None:
            return None
        try:
            record = self.repository.get(int(key))
            if record is None:
                raise RecordNotFoundError('This category no longer exists. Refresh the list.')
            return record
        except RepositoryError as error:
            self.status(str(error), error=True)
            return None

    def view_clicked_row(self, event):
        if self.table.tree.identify_row(event.y):
            self.view()

    def view(self):
        record = self.selected_record()
        if record is not None:
            FormDialog(self, 'View Category', (('category_id', 'ID'), *FIELDS), values=record)

    def add(self):
        def save(values):
            self.repository.create(values['category_name'], values['description'])
            self.refresh('Category added.')

        FormDialog(self, 'Add Category', FIELDS, on_save=save, on_error=self.status)

    def edit(self):
        record = self.selected_record()
        if record is None:
            return

        def save(values):
            self.repository.update(record['category_id'], values['category_name'], values['description'])
            self.refresh('Category updated.')

        FormDialog(self, 'Edit Category', FIELDS, values=record, on_save=save, on_error=self.status)

    def delete(self):
        record = self.selected_record()
        if record is None:
            return
        confirmed = messagebox.askyesno('Delete Category', f'Delete "{record["category_name"]}"?', parent=self)
        if not confirmed:
            return
        try:
            self.repository.delete(record['category_id'])
        except RepositoryError as error:
            self.status(str(error), error=True)
            return
        self.refresh('Category deleted.')
