import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from repositories.base_repository import RepositoryError, ValidationError
from ui.components.form_dialog import FormDialog
from ui.theme import BORDER, DANGER, DANGER_BG, FONT_FAMILY, MUTED, SUCCESS, SUCCESS_BG, SURFACE, TEXT, WARNING, WARNING_BG

COLUMNS = (
    ('batch_id', 'Batch ID', 65),
    ('ingredient_name', 'Ingredient', 130),
    ('category_name', 'Category', 90),
    ('remaining_quantity', 'Stock Qty', 85),
    ('unit', 'Unit', 48),
    ('reorder_level', 'Min Stock', 72),
    ('purchase_date', 'Purchase Date', 96),
    ('shelf_life', 'Shelf Life(d)', 80),
    ('expiry_date', 'Expiry Date', 96),
    ('supplier_name', 'Supplier', 125),
    ('status', 'Status Alert', 110),
)

SORT_MAP = {
    'Purchase Date (Newest)': 'purchase_date_desc',
    'Purchase Date (Oldest)': 'purchase_date_asc',
    'Stock Qty (Low to High)': 'qty_asc',
    'Stock Qty (High to Low)': 'qty_desc',
    'Expiry Date (Soonest)': 'expiry_asc',
    'Batch ID (Newest)': 'id_desc',
}

TABS = (
    ('ALL', 'ALL', '📋 All Stock'),
    ('Meats', 'ALL', '🥩 Meats'),
    ('Vegetables', 'ALL', '🥬 Vegetables'),
    ('Fruits', 'ALL', '🍓 Fruits'),
    ('Seasonings', 'ALL', '🧂 Seasonings'),
    ('ALL', 'EXPIRED', '⏰ Expired / Expiring'),
    ('ALL', 'LOW_STOCK', '📉 Low Stock Alerts'),
)


class InventoryPage(ttk.Frame):
    def __init__(self, parent, inventory_service, status):
        super().__init__(parent)
        self.service = inventory_service
        self.status = status
        self.current_rows = {}

        self._build_kpi_bar()
        self._build_table_card()
        self.refresh()

    def _build_kpi_bar(self):
        bar = ttk.Frame(self)
        bar.pack(fill='x', pady=(0, 10))

        self.kpi_t1 = tk.StringVar(self, value='Total Stock Batches')
        self.kpi_t2 = tk.StringVar(self, value='Expired / Expiring')
        self.kpi_t3 = tk.StringVar(self, value='Low Stock')
        self.kpi_v1 = tk.StringVar(self, value='0')
        self.kpi_v2 = tk.StringVar(self, value='0')
        self.kpi_v3 = tk.StringVar(self, value='0')

        self._make_pill(bar, self.kpi_t1, self.kpi_v1, SUCCESS_BG, SUCCESS)
        self._make_pill(bar, self.kpi_t2, self.kpi_v2, DANGER_BG, DANGER)
        self._make_pill(bar, self.kpi_t3, self.kpi_v3, WARNING_BG, WARNING)

    def _make_pill(self, parent, tvar, vvar, bg, fg):
        pill = tk.Frame(parent, bg=bg, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=8)
        pill.pack(side='left', fill='x', expand=True, padx=(0, 10))
        tk.Label(pill, textvariable=tvar, bg=bg, fg=MUTED, font=(FONT_FAMILY, 9)).pack(anchor='w')
        tk.Label(pill, textvariable=vvar, bg=bg, fg=fg, font=(FONT_FAMILY, 16, 'bold')).pack(anchor='w')

    def _build_table_card(self):
        card = tk.Frame(self, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=14, pady=12)
        card.pack(fill='both', expand=True)

        toolbar = tk.Frame(card, bg=SURFACE)
        toolbar.pack(fill='x', pady=(0, 8))
        tk.Label(toolbar, text='Sort:', bg=SURFACE, fg=MUTED, font=(FONT_FAMILY, 10)).pack(side='left')
        self.sort_var = tk.StringVar(self, value='Purchase Date (Newest)')
        sort_cb = ttk.Combobox(toolbar, textvariable=self.sort_var, values=list(SORT_MAP.keys()), state='readonly', width=22)
        sort_cb.pack(side='left', padx=(4, 12))
        sort_cb.bind('<<ComboboxSelected>>', lambda _e: self.refresh())

        tk.Label(toolbar, text='Search:', bg=SURFACE, fg=MUTED, font=(FONT_FAMILY, 10)).pack(side='left')
        self.search_var = tk.StringVar(self)
        s_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=18)
        s_entry.pack(side='left', padx=(4, 6))
        s_entry.bind('<Return>', lambda _e: self.refresh())
        ttk.Button(toolbar, text='Go', command=self.refresh).pack(side='left', padx=(0, 12))

        ttk.Button(toolbar, text='View', command=self._view_selected).pack(side='left', padx=(0, 6))
        ttk.Button(toolbar, text='➖ Use / Deduct', style='Primary.TButton', command=self._consume_selected).pack(side='left', padx=(0, 6))
        ttk.Button(toolbar, text='🗑️ Delete', style='Danger.TButton', command=self._delete_selected).pack(side='left', padx=(0, 6))
        ttk.Button(toolbar, text='Refresh', command=self.refresh).pack(side='right')

        self.notebook = ttk.Notebook(card)
        self.notebook.pack(fill='both', expand=True)
        self.trees = {}

        for cat_f, alert_f, label in TABS:
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=f'  {label}  ')
            tree = self._create_tree(frame)
            self.trees[(cat_f, alert_f)] = tree

        self.notebook.bind('<<NotebookTabChanged>>', lambda _e: self._update_kpis())

    def _create_tree(self, parent):
        tree = ttk.Treeview(parent, columns=[c[0] for c in COLUMNS], show='headings', selectmode='browse')
        for cid, title, w in COLUMNS:
            tree.heading(cid, text=title)
            anchor = 'center' if cid in ('batch_id', 'remaining_quantity', 'unit', 'reorder_level', 'purchase_date', 'shelf_life', 'expiry_date', 'status') else 'w'
            tree.column(cid, width=w, anchor=anchor, minwidth=45)

        tree.tag_configure('expired', background=DANGER_BG, foreground=DANGER)
        tree.tag_configure('expiring', background='#FFF8EC', foreground='#A66A14')
        tree.tag_configure('low', background=WARNING_BG, foreground=WARNING)
        tree.tag_configure('even', background='#F8FAF6')
        tree.tag_configure('odd', background='#FFFFFF')

        ys = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        xs = ttk.Scrollbar(parent, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=ys.set, xscrollcommand=xs.set)
        tree.grid(row=0, column=0, sticky='nsew')
        ys.grid(row=0, column=1, sticky='ns')
        xs.grid(row=1, column=0, sticky='ew')
        parent.rowconfigure(0, weight=1)
        parent.columnconfigure(0, weight=1)
        tree.bind('<Double-1>', lambda _e: self._view_selected())
        return tree

    def _active_tab_key(self):
        idx = self.notebook.index(self.notebook.select())
        cat_f, alert_f, _ = TABS[idx]
        return cat_f, alert_f

    def refresh(self):
        sort_key = SORT_MAP.get(self.sort_var.get(), 'purchase_date_desc')
        search = self.search_var.get()
        try:
            for (cat_f, alert_f), tree in self.trees.items():
                rows = self.service.list_batches(category_filter=cat_f, alert_filter=alert_f, search=search, sort_by=sort_key)
                self.current_rows[(cat_f, alert_f)] = rows
                for item in tree.get_children():
                    tree.delete(item)
                for i, r in enumerate(rows):
                    tag = r['tag'] if r['tag'] != 'normal' else ('even' if i % 2 == 0 else 'odd')
                    tree.insert('', 'end', iid=str(r['batch_id']), values=(
                        r['batch_id'], r['ingredient_name'], r['category_name'], r['remaining_quantity'],
                        r['unit'], r['reorder_level'], r['purchase_date'], r['shelf_life'],
                        r['expiry_date'], r['supplier_name'], r['status']
                    ), tags=(tag,))
        except RepositoryError as err:
            self.status(str(err), error=True)
            return
        self._update_kpis()
        total_all = len(self.current_rows.get(('ALL', 'ALL'), []))
        self.status(f'{total_all} inventory batch(es) loaded from MySQL.')

    def _update_kpis(self):
        key = self._active_tab_key()
        rows = self.current_rows.get(key, [])
        cat_f, alert_f = key
        if alert_f == 'EXPIRED':
            self.kpi_t1.set('Exp / Soon Batches')
            self.kpi_t2.set('Expired / Expiring')
            self.kpi_t3.set('Also Low Stock')
        elif alert_f == 'LOW_STOCK':
            self.kpi_t1.set('Low Stock Batches')
            self.kpi_t2.set('Also Exp / Soon')
            self.kpi_t3.set('Low Stock')
        elif cat_f != 'ALL':
            self.kpi_t1.set(f'{cat_f} Batches')
            self.kpi_t2.set(f'{cat_f} Exp / Soon')
            self.kpi_t3.set(f'{cat_f} Low Stock')
        else:
            self.kpi_t1.set('Total Stock Batches')
            self.kpi_t2.set('Expired / Expiring')
            self.kpi_t3.set('Low Stock')

        self.kpi_v1.set(str(len(rows)))
        self.kpi_v2.set(str(sum(1 for r in rows if r['is_expiring'])))
        self.kpi_v3.set(str(sum(1 for r in rows if r['is_low'])))

    def _selected_batch(self):
        key = self._active_tab_key()
        tree = self.trees[key]
        sel = tree.selection()
        if not sel:
            return None
        bid = int(sel[0])
        return next((r for r in self.current_rows.get(key, []) if r['batch_id'] == bid), None)

    def _view_selected(self):
        rec = self._selected_batch()
        if not rec:
            messagebox.showinfo('No Selection', 'Select a batch row first.', parent=self)
            return
        fields = (
            ('batch_id', 'Batch ID'), ('purchase_reference', 'Purchase Ref'),
            ('ingredient_name', 'Ingredient'), ('category_name', 'Category'),
            ('remaining_quantity', 'Remaining Qty'), ('unit', 'Unit'),
            ('reorder_level', 'Min Stock'), ('purchase_date', 'Purchase Date'),
            ('expiry_date', 'Expiry Date'), ('supplier_name', 'Supplier'), ('status', 'Alert Status'),
        )
        FormDialog(self, 'View Inventory Batch', fields, values=rec)

    def _consume_selected(self):
        rec = self._selected_batch()
        if not rec:
            messagebox.showinfo('No Selection', 'Select a batch row to deduct stock from.', parent=self)
            return
        if rec['remaining_quantity'] <= 0:
            messagebox.showwarning('Empty Batch', 'This batch already has 0 remaining.', parent=self)
            return
        amount = simpledialog.askfloat(
            'Use / Deduct Stock',
            f"{rec['ingredient_name']} (Batch #{rec['batch_id']}, Remaining: {rec['remaining_quantity']} {rec['unit']})\nEnter quantity used:",
            minvalue=0.001, maxvalue=rec['remaining_quantity'], parent=self,
        )
        if amount is None:
            return
        try:
            self.service.consume_batch(rec['batch_id'], amount)
        except (RepositoryError, ValidationError) as err:
            messagebox.showerror('Error', str(err), parent=self)
            self.status(str(err), error=True)
            return
        self.refresh()
        self.status(f"Deducted {amount} {rec['unit']} from Batch #{rec['batch_id']} in MySQL.")

    def _delete_selected(self):
        rec = self._selected_batch()
        if not rec:
            messagebox.showinfo('No Selection', 'Select a batch row to delete.', parent=self)
            return
        if not messagebox.askyesno('Confirm Delete', f"Delete Batch #{rec['batch_id']} ({rec['ingredient_name']}) and its purchase receipt?", parent=self):
            return
        try:
            self.service.delete_batch(rec['batch_id'])
        except RepositoryError as err:
            messagebox.showerror('Delete Error', str(err), parent=self)
            self.status(str(err), error=True)
            return
        self.refresh()
        self.status(f"Deleted Batch #{rec['batch_id']} from MySQL.")