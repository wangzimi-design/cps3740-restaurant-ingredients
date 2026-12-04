from tkinter import ttk

from ui.theme import SPACING


class DashboardPage(ttk.Frame):
    def __init__(self, parent, navigate):
        super().__init__(parent)
        ttk.Label(self, text='Restaurant Inventory and Procurement', style='Title.TLabel').pack(anchor='w')
        ttk.Label(self, text='Manage ingredient categories and access the project modules from the sidebar.',
                  style='Muted.TLabel', wraplength=555).pack(anchor='w', pady=(SPACING, SPACING * 2))
        ttk.Button(self, text='Open Categories', style='Primary.TButton',
                   command=lambda: navigate('Categories')).pack(anchor='w')
