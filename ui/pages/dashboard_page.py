import tkinter as tk
from tkinter import ttk

from repositories.base_repository import RepositoryError
from ui.theme import BORDER, DANGER, DANGER_BG, FONT_FAMILY, MUTED, SPACING, SUCCESS, SUCCESS_BG, SURFACE, TEXT, WARNING, WARNING_BG


class DashboardPage(ttk.Frame):
    def __init__(self, parent, navigate, inventory_service=None, status=None):
        super().__init__(parent)
        self.navigate = navigate
        self.inventory_service = inventory_service
        self.status = status

        ttk.Label(self, text='Restaurant Inventory & Procurement Hub', style='Title.TLabel').pack(anchor='w')
        ttk.Label(
            self,
            text='Live MySQL-backed kitchen stock, wholesale entry (Single & Excel Batch), expiry tracking, and reports.',
            style='Muted.TLabel', wraplength=680
        ).pack(anchor='w', pady=(SPACING, SPACING * 2))

        kpi_row = ttk.Frame(self)
        kpi_row.pack(fill='x', pady=(0, SPACING * 2))

        self.var_total = tk.StringVar(self, value='-')
        self.var_exp = tk.StringVar(self, value='-')
        self.var_low = tk.StringVar(self, value='-')

        self._make_card(kpi_row, 'Total Stock Batches', self.var_total, SUCCESS_BG, SUCCESS)
        self._make_card(kpi_row, 'Expired / Expiring Soon', self.var_exp, DANGER_BG, DANGER)
        self._make_card(kpi_row, 'Low Stock Alerts', self.var_low, WARNING_BG, WARNING)

        actions_card = tk.Frame(self, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=20, pady=18)
        actions_card.pack(fill='x')
        tk.Label(
            actions_card, text='Quick Navigation',
            bg=SURFACE, fg=TEXT, font=(FONT_FAMILY, 12, 'bold')
        ).pack(anchor='w', pady=(0, 10))
        tk.Label(
            actions_card,
            text='Use Purchases for Wholesale Entry (Single or Excel/CSV Batch Import), Inventory for category tabs & stock alerts, and Reports for table summaries.',
            bg=SURFACE, fg=MUTED, font=(FONT_FAMILY, 10), wraplength=700, justify='left'
        ).pack(anchor='w', pady=(0, 14))

        btn_bar = tk.Frame(actions_card, bg=SURFACE)
        btn_bar.pack(fill='x')
        ttk.Button(btn_bar, text='📝 Wholesale Entry (Purchases)', style='Primary.TButton',
                   command=lambda: navigate('Purchases')).pack(side='left', padx=(0, 10))
        ttk.Button(btn_bar, text='📦 Inventory & Alerts',
                   command=lambda: navigate('Inventory')).pack(side='left', padx=(0, 10))
        ttk.Button(btn_bar, text='📂 Categories',
                   command=lambda: navigate('Categories')).pack(side='left', padx=(0, 10))
        ttk.Button(btn_bar, text='📊 Reports',
                   command=lambda: navigate('Reports')).pack(side='left')

        self.refresh_summary()

    def _make_card(self, parent, title, var, bg, fg):
        card = tk.Frame(parent, bg=bg, highlightbackground=BORDER, highlightthickness=1, padx=18, pady=12)
        card.pack(side='left', fill='x', expand=True, padx=(0, 12))
        tk.Label(card, text=title, bg=bg, fg=MUTED, font=(FONT_FAMILY, 10)).pack(anchor='w')
        tk.Label(card, textvariable=var, bg=bg, fg=fg, font=(FONT_FAMILY, 22, 'bold')).pack(anchor='w', pady=(4, 0))

    def refresh_summary(self):
        if self.inventory_service is None:
            return
        try:
            counts = self.inventory_service.get_summary_counts()
            self.var_total.set(str(counts['total_batches']))
            self.var_exp.set(str(counts['expiring_count']))
            self.var_low.set(str(counts['low_stock_count']))
        except RepositoryError as err:
            if self.status:
                self.status(str(err), error=True)