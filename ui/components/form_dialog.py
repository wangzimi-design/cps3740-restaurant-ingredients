import tkinter as tk
from tkinter import ttk

from repositories.base_repository import RepositoryError
from ui.theme import BACKGROUND, PAGE_PAD, SPACING


class FormDialog(tk.Toplevel):
    def __init__(self, parent, title, fields, *, values=None, on_save=None, on_error=None):
        super().__init__(parent)
        self.title(title)
        self.transient(parent.winfo_toplevel())
        self.configure(background=BACKGROUND)
        self.resizable(True, False)
        self.minsize(420, 1)
        self.on_save = on_save
        self.on_error = on_error
        self.variables = {}
        self.error = tk.StringVar(self)
        values = values or {}

        form = ttk.Frame(self, padding=PAGE_PAD)
        form.pack(fill='both', expand=True)
        form.columnconfigure(0, weight=1)
        first_entry = None
        for index, (name, label) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=index * 2, column=0, sticky='w')
            value = values.get(name)
            variable = tk.StringVar(self, value='' if value is None else value)
            self.variables[name] = variable
            entry = ttk.Entry(form, textvariable=variable, width=45)
            entry.grid(row=index * 2 + 1, column=0, sticky='ew', pady=(0, SPACING))
            if on_save is None:
                entry.state(['readonly'])
            if first_entry is None:
                first_entry = entry

        buttons_row = len(fields) * 2 + 1
        ttk.Label(form, textvariable=self.error, style='Error.TLabel', wraplength=370).grid(
            row=buttons_row - 1, column=0, sticky='ew')
        buttons = ttk.Frame(form)
        buttons.grid(row=buttons_row, column=0, sticky='e', pady=(SPACING, 0))
        ttk.Button(buttons, text='Cancel' if on_save else 'Close', command=self.destroy).pack(side='left')
        if on_save is not None:
            ttk.Button(buttons, text='Save', style='Primary.TButton', command=self.submit).pack(
                side='left', padx=(SPACING, 0))
            self.bind('<Return>', lambda event: self.submit())
        self.bind('<Escape>', lambda event: self.destroy())
        self.update_idletasks()
        self.grab_set()
        if first_entry is not None:
            first_entry.focus_set()

    def submit(self):
        if self.on_save is None:
            return
        try:
            self.on_save({name: variable.get() for name, variable in self.variables.items()})
        except RepositoryError as error:
            self.error.set(str(error))
            if self.on_error is not None:
                self.on_error(str(error), error=True)
            return
        self.destroy()
