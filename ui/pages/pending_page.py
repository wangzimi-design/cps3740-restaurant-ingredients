from tkinter import ttk

from ui.components.data_table import DataTable
from ui.theme import SPACING


class PendingPage(ttk.Frame):
    def __init__(self, parent, *, message, actions, columns=()):
        super().__init__(parent)
        ttk.Label(self, text=message, style='Muted.TLabel', wraplength=540).pack(anchor='w')
        toolbar = ttk.Frame(self)
        toolbar.pack(fill='x', pady=(SPACING * 2, SPACING))
        for action in actions:
            ttk.Button(toolbar, text=action, state='disabled').pack(side='left', padx=(0, SPACING))
        if columns:
            DataTable(self, columns, key=columns[0][0]).pack(fill='both', expand=True)
