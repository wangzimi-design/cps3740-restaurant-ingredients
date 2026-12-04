import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from repositories.base_repository import RepositoryError
from ui.theme import BORDER, FONT_FAMILY, MUTED, SPACING, SURFACE, TEXT


class ReportsPage(ttk.Frame):
    def __init__(self, parent, inventory_service, status):
        super().__init__(parent)
        self.service = inventory_service
        self.status = status
        self.inv_rows = []
        self.proc_rows = []

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill='both', expand=True)

        self.inv_tab = ttk.Frame(self.notebook, padding=SPACING)
        self.proc_tab = ttk.Frame(self.notebook, padding=SPACING)
        self.notebook.add(self.inv_tab, text='  📦 Inventory Batches Report  ')
        self.notebook.add(self.proc_tab, text='  🧾 Procurement Receipts Report  ')

        self._build_inv_tab()
        self._build_proc_tab()
        self.refresh_reports()

    def _build_inv_tab(self):
        top = tk.Frame(self.inv_tab, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=10)
        top.pack(fill='x', pady=(0, SPACING))
        self.inv_summary = tk.StringVar(self, value='Loading inventory report...')
        tk.Label(top, textvariable=self.inv_summary, bg=SURFACE, fg=TEXT, font=(FONT_FAMILY, 11, 'bold')).pack(side='left')
        ttk.Button(top, text='📥 Export CSV', command=lambda: self._export(self.inv_rows, 'inventory_report.csv')).pack(side='right')
        ttk.Button(top, text='Refresh', command=self.refresh_reports).pack(side='right', padx=(0, 8))

        cols = (('batch_id', 'Batch ID', 65), ('ingredient_name', 'Ingredient', 140), ('category_name', 'Category', 100),
                ('remaining_quantity', 'Remaining', 85), ('unit', 'Unit', 50), ('expiry_date', 'Expiry Date', 95),
                ('supplier_name', 'Supplier', 135), ('status', 'Status', 110))
        self.inv_tree = self._make_tree(self.inv_tab, cols)

    def _build_proc_tab(self):
        top = tk.Frame(self.proc_tab, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=10)
        top.pack(fill='x', pady=(0, SPACING))
        self.proc_summary = tk.StringVar(self, value='Loading procurement report...')
        tk.Label(top, textvariable=self.proc_summary, bg=SURFACE, fg=TEXT, font=(FONT_FAMILY, 11, 'bold')).pack(side='left')
        ttk.Button(top, text='📥 Export CSV', command=lambda: self._export(self.proc_rows, 'procurement_report.csv')).pack(side='right')
        ttk.Button(top, text='Refresh', command=self.refresh_reports).pack(side='right', padx=(0, 8))

        cols = (('purchase_reference', 'Ref', 130), ('purchase_date', 'Date', 95), ('supplier_name', 'Supplier', 135),
                ('category_name', 'Category', 95), ('ingredient_name', 'Ingredient', 135),
                ('purchased_quantity', 'Qty', 80), ('unit', 'Unit', 50),
                ('actual_unit_price', 'Unit Price', 85), ('line_total_cny', 'Total (CNY)', 95))
        self.proc_tree = self._make_tree(self.proc_tab, cols)

    def _make_tree(self, parent, cols):
        box = ttk.Frame(parent)
        box.pack(fill='both', expand=True)
        tree = ttk.Treeview(box, columns=[c[0] for c in cols], show='headings')
        for cid, title, w in cols:
            tree.heading(cid, text=title)
            tree.column(cid, width=w, anchor='w')
        ys = ttk.Scrollbar(box, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=ys.set)
        tree.pack(side='left', fill='both', expand=True)
        ys.pack(side='right', fill='y')
        return tree

    def refresh_reports(self):
        try:
            self.inv_rows = self.service.get_inventory_report()
            self.proc_rows = self.service.get_procurement_report()
        except RepositoryError as err:
            self.inv_summary.set('Report unavailable offline.')
            self.proc_summary.set('Report unavailable offline.')
            self.status(str(err), error=True)
            return

        for item in self.inv_tree.get_children():
            self.inv_tree.delete(item)
        total_val = 0.0
        for r in self.inv_rows:
            total_val += float(r['remaining_quantity']) * float(r['actual_unit_price'])
            self.inv_tree.insert('', 'end', values=(
                r['batch_id'], r['ingredient_name'], r['category_name'], r['remaining_quantity'],
                r['unit'], r['expiry_date'], r['supplier_name'], r['status']
            ))
        self.inv_summary.set(f"Total Batches: {len(self.inv_rows)}  |  Estimated Stock Value: ¥{total_val:,.2f}")

        for item in self.proc_tree.get_children():
            self.proc_tree.delete(item)
        total_spend = sum(float(r['line_total_cny']) for r in self.proc_rows)
        for r in self.proc_rows:
            self.proc_tree.insert('', 'end', values=(
                r['purchase_reference'], str(r['purchase_date']), r['supplier_name'], r['category_name'],
                r['ingredient_name'], r['purchased_quantity'], r['unit'], r['actual_unit_price'], r['line_total_cny']
            ))
        self.proc_summary.set(f"Total Receipts: {len(self.proc_rows)}  |  Total Spend: ¥{total_spend:,.2f}")
        self.status('Inventory and Procurement reports updated.')

    def _export(self, rows, default_name):
        if not rows:
            messagebox.showinfo('Empty Report', 'No records to export.', parent=self)
            return
        path = filedialog.asksaveasfilename(title='Export Report CSV', defaultextension='.csv',
                                           initialfile=default_name, filetypes=[('CSV Files', '*.csv')])
        if not path:
            return
        keys = list(rows[0].keys())
        with open(path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(rows)
        messagebox.showinfo('Exported', f'Report saved to:\n{path}', parent=self)