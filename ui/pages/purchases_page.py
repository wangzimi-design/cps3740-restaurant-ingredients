import csv
import datetime as dt
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from repositories.base_repository import RepositoryError, ValidationError
from ui.components.form_dialog import FormDialog
from ui.theme import ACCENT, BORDER, FONT_FAMILY, MUTED, SPACING, SURFACE, TEXT

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

CATEGORIES = ('Meats', 'Vegetables', 'Fruits', 'Seasonings')
ALLOWED_UNITS = ('kg', 'g', 'L', 'ml', 'pcs')


def today_str(offset=0):
    return (dt.date.today() + dt.timedelta(days=offset)).strftime('%Y-%m-%d')


class PurchasesPage(ttk.Frame):
    def __init__(self, parent, procurement_service, inventory_service, status):
        super().__init__(parent)
        self.service = procurement_service
        self.inventory_service = inventory_service
        self.status = status
        self.session_items = []

        self._build_entry_card()
        self._build_bottom_tabs()
        self.refresh_history()

    def _build_entry_card(self):
        card = tk.Frame(self, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=12)
        card.pack(fill='x', pady=(0, 12))

        top_bar = tk.Frame(card, bg=SURFACE)
        top_bar.pack(fill='x', pady=(0, 8))
        tk.Label(top_bar, text='🌱 Wholesale Ingredient Entry (MySQL Connected)', bg=SURFACE, fg=TEXT,
                 font=(FONT_FAMILY, 12, 'bold')).pack(side='left')

        mode_box = tk.Frame(top_bar, bg=SURFACE)
        mode_box.pack(side='right')
        self.btn_single = ttk.Button(mode_box, text='✏️ Single Entry', style='Primary.TButton',
                                     command=lambda: self._switch_mode('single'))
        self.btn_single.pack(side='left', padx=(0, 6))
        self.btn_batch = ttk.Button(mode_box, text='📊 Excel / CSV Batch Import',
                                    command=lambda: self._switch_mode('batch'))
        self.btn_batch.pack(side='left')

        self.entry_box = tk.Frame(card, bg=SURFACE)
        self.entry_box.pack(fill='x')
        self._build_single_panel()
        self._build_batch_panel()
        self._switch_mode('single')

    def _build_single_panel(self):
        self.single_panel = tk.Frame(self.entry_box, bg=SURFACE)
        self.var_name = tk.StringVar(self)
        self.var_category = tk.StringVar(self, value='Meats')
        self.var_qty = tk.StringVar(self, value='10')
        self.var_unit = tk.StringVar(self, value='kg')
        self.var_min_stock = tk.StringVar(self, value='5')
        self.var_purchase_date = tk.StringVar(self, value=today_str(0))
        self.var_shelf_life = tk.StringVar(self, value='7')
        self.var_expiry_date = tk.StringVar(self, value=today_str(7))
        self.var_supplier = tk.StringVar(self)
        self.var_price = tk.StringVar(self, value='10.00')

        self.var_purchase_date.trace_add('write', self._auto_calc_expiry)
        self.var_shelf_life.trace_add('write', self._auto_calc_expiry)

        grid = tk.Frame(self.single_panel, bg=SURFACE)
        grid.pack(fill='x')
        for c in range(5):
            grid.columnconfigure(c, weight=1)

        def add_field(r, c, label, fn):
            cell = tk.Frame(grid, bg=SURFACE)
            cell.grid(row=r, column=c, sticky='ew', padx=5, pady=3)
            tk.Label(cell, text=label, bg=SURFACE, fg=MUTED, font=(FONT_FAMILY, 9, 'bold'), anchor='w').pack(fill='x')
            fn(cell).pack(fill='x', pady=(2, 0))

        add_field(0, 0, 'Ingredient Name *', lambda p: ttk.Entry(p, textvariable=self.var_name))
        add_field(0, 1, 'Category *', lambda p: ttk.Combobox(p, textvariable=self.var_category, values=CATEGORIES, state='readonly'))
        add_field(0, 2, 'Quantity *', lambda p: ttk.Entry(p, textvariable=self.var_qty))
        add_field(0, 3, 'Unit (kg/g/L/ml/pcs) *', lambda p: ttk.Combobox(p, textvariable=self.var_unit, values=ALLOWED_UNITS, state='readonly'))
        add_field(0, 4, 'Min Stock Alert *', lambda p: ttk.Entry(p, textvariable=self.var_min_stock))

        add_field(1, 0, 'Purchase Date (YYYY-MM-DD)', lambda p: ttk.Entry(p, textvariable=self.var_purchase_date))
        add_field(1, 1, 'Shelf Life (Days)', lambda p: ttk.Entry(p, textvariable=self.var_shelf_life))
        add_field(1, 2, 'Expiry Date (Auto / Editable)', lambda p: ttk.Entry(p, textvariable=self.var_expiry_date))
        add_field(1, 3, 'Supplier *', lambda p: ttk.Entry(p, textvariable=self.var_supplier))
        add_field(1, 4, 'Unit Price (CNY) *', lambda p: ttk.Entry(p, textvariable=self.var_price))

        btn_row = tk.Frame(self.single_panel, bg=SURFACE)
        btn_row.pack(fill='x', pady=(8, 0), padx=5)
        self.hint_var = tk.StringVar(self, value='Adding a receipt inserts into MySQL purchases; trigger auto-creates inventory batch.')
        tk.Label(btn_row, textvariable=self.hint_var, bg=SURFACE, fg=MUTED, font=(FONT_FAMILY, 9)).pack(side='left')
        ttk.Button(btn_row, text='🧹 Clear', command=self._clear_form).pack(side='right', padx=(6, 0))
        ttk.Button(btn_row, text='✨ Add to Stock', style='Primary.TButton', command=self._add_single).pack(side='right')

    def _build_batch_panel(self):
        self.batch_panel = tk.Frame(self.entry_box, bg='#F8FAF6', padx=14, pady=12,
                                    highlightbackground=BORDER, highlightthickness=1)
        tk.Label(self.batch_panel, text='Batch Import Procurement Sheet into MySQL', bg='#F8FAF6', fg=TEXT,
                 font=(FONT_FAMILY, 10, 'bold')).pack(anchor='w')
        tip = 'Supports .xlsx & .csv' if HAS_OPENPYXL else 'Supports .csv (install openpyxl for .xlsx)'
        tk.Label(self.batch_panel, text=f'Columns: Ingredient Name, Category, Quantity, Unit, Min Stock, Purchase Date, Shelf Life, Expiry Date, Supplier, Unit Price  |  {tip}',
                 bg='#F8FAF6', fg=MUTED, font=(FONT_FAMILY, 9)).pack(anchor='w', pady=(3, 8))
        btns = tk.Frame(self.batch_panel, bg='#F8FAF6')
        btns.pack(fill='x')
        ttk.Button(btns, text='📥 Download CSV Template', command=self._export_template).pack(side='left', padx=(0, 8))
        ttk.Button(btns, text='📂 Select Excel / CSV File', style='Primary.TButton', command=self._import_file).pack(side='left')
        self.batch_status = tk.StringVar(self, value='')
        tk.Label(btns, textvariable=self.batch_status, bg='#F8FAF6', fg=ACCENT, font=(FONT_FAMILY, 9, 'bold')).pack(side='left', padx=12)

    def _switch_mode(self, mode):
        self.single_panel.pack_forget()
        self.batch_panel.pack_forget()
        if mode == 'single':
            self.single_panel.pack(fill='x')
            self.btn_single.configure(style='Primary.TButton')
            self.btn_batch.configure(style='TButton')
        else:
            self.batch_panel.pack(fill='x')
            self.btn_single.configure(style='TButton')
            self.btn_batch.configure(style='Primary.TButton')

    def _build_bottom_tabs(self):
        card = tk.Frame(self, bg=SURFACE, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=12)
        card.pack(fill='both', expand=True)

        bar = tk.Frame(card, bg=SURFACE)
        bar.pack(fill='x', pady=(0, 6))
        tk.Label(bar, text='🧾 Current Wholesale Batch & MySQL Purchase History', bg=SURFACE, fg=TEXT,
                 font=(FONT_FAMILY, 12, 'bold')).pack(side='left')

        search_box = tk.Frame(bar, bg=SURFACE)
        search_box.pack(side='right')
        self.search_var = tk.StringVar(self)
        ttk.Label(search_box, text='Search:', style='Card.TLabel').pack(side='left', padx=(0, 4))
        e = ttk.Entry(search_box, textvariable=self.search_var, width=20)
        e.pack(side='left', padx=(0, 6))
        e.bind('<Return>', lambda _ev: self.refresh_history())
        ttk.Button(search_box, text='Refresh', command=self.refresh_history).pack(side='left', padx=(0, 6))
        ttk.Button(search_box, text='View Selected', command=self._view_selected_purchase).pack(side='left')

        self.notebook = ttk.Notebook(card)
        self.notebook.pack(fill='both', expand=True)

        self.history_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.history_tab, text='  📋 All MySQL Purchases  ')
        self.history_tree = self._make_history_tree(self.history_tab)

    def _make_history_tree(self, parent):
        cols = (('purchase_reference', 'Ref', 135), ('purchase_date', 'Purchase Date', 95),
                ('ingredient_name', 'Ingredient', 140), ('category_name', 'Category', 95),
                ('purchased_quantity', 'Purchased', 85), ('remaining_quantity', 'Remaining', 85),
                ('unit', 'Unit', 50), ('actual_unit_price', 'Unit Price', 85),
                ('expiry_date', 'Expiry Date', 95), ('supplier_name', 'Supplier', 130))
        tree = ttk.Treeview(parent, columns=[c[0] for c in cols], show='headings', selectmode='browse')
        for cid, title, w in cols:
            tree.heading(cid, text=title)
            tree.column(cid, width=w, anchor='center' if cid in ('purchase_date', 'purchased_quantity', 'remaining_quantity', 'unit', 'actual_unit_price', 'expiry_date') else 'w')
        ys = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=ys.set)
        tree.pack(side='left', fill='both', expand=True)
        ys.pack(side='right', fill='y')
        tree.bind('<Double-1>', lambda _e: self._view_selected_purchase())
        return tree

    def _auto_calc_expiry(self, *_):
        try:
            p_dt = dt.datetime.strptime(self.var_purchase_date.get().strip(), '%Y-%m-%d').date()
            days = int(self.var_shelf_life.get().strip())
            self.var_expiry_date.set((p_dt + dt.timedelta(days=days)).strftime('%Y-%m-%d'))
        except ValueError:
            pass

    def _clear_form(self):
        self.var_name.set('')
        self.var_qty.set('10')
        self.var_min_stock.set('5')
        self.var_purchase_date.set(today_str(0))
        self.var_shelf_life.set('7')
        self.var_supplier.set('')
        self.var_price.set('10.00')

    def _add_single(self):
        data = {
            'name': self.var_name.get(),
            'category': self.var_category.get(),
            'qty': self.var_qty.get(),
            'unit': self.var_unit.get(),
            'min_stock': self.var_min_stock.get(),
            'purchase_date': self.var_purchase_date.get(),
            'shelf_life': self.var_shelf_life.get(),
            'expiry_date': self.var_expiry_date.get(),
            'supplier': self.var_supplier.get(),
            'unit_price': self.var_price.get(),
        }
        try:
            res = self.service.record_wholesale_entry(data)
        except (RepositoryError, ValidationError) as err:
            messagebox.showwarning('Entry Error', str(err), parent=self)
            self.status(str(err), error=True)
            return

        data.update(res)
        self.session_items.insert(0, data)
        self._refresh_session_tabs()
        self.refresh_history()
        self._clear_form()
        msg = f"Saved to MySQL ({res['purchase_reference']}) -> Batch #{res['batch_id']} ready."
        self.hint_var.set(msg)
        self.status(msg)

    def _export_template(self):
        path = filedialog.asksaveasfilename(title='Save CSV Template', defaultextension='.csv',
                                           initialfile='ingredient_import_template.csv', filetypes=[('CSV Files', '*.csv')])
        if not path:
            return
        headers = ['Ingredient Name', 'Category', 'Quantity', 'Unit', 'Min Stock', 'Purchase Date', 'Shelf Life (Days)', 'Expiry Date', 'Supplier', 'Unit Price']
        rows = [
            ['Free-Range Chicken', 'Meats', '2', 'pcs', '4', today_str(-1), '5', today_str(4), 'Green Valley Farm', '28.50'],
            ['Free-Range Chicken', 'Meats', '3', 'pcs', '4', today_str(0), '5', today_str(5), 'Green Valley Farm', '28.50'],
            ['Organic Tomatoes', 'Vegetables', '2', 'kg', '5', today_str(-2), '5', today_str(3), 'Morning Dew Greens', '6.80'],
            ['Shine Muscat Grapes', 'Fruits', '8', 'kg', '3', today_str(0), '5', today_str(5), 'Orchard Fresh Co.', '18.00'],
            ['Sichuan Peppercorns', 'Seasonings', '3', 'kg', '2', today_str(-40), '30', today_str(-10), 'Spice Route Trading', '35.00'],
        ]
        with open(path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        messagebox.showinfo('Template Saved', f'Saved to:\n{path}', parent=self)

    def _import_file(self):
        filetypes = [('Excel / CSV Files', '*.xlsx *.csv')] if HAS_OPENPYXL else [('CSV Files', '*.csv')]
        path = filedialog.askopenfilename(title='Select Batch Import File', filetypes=filetypes)
        if not path:
            return
        try:
            imported = self.service.import_batch_file(path)
        except Exception as err:
            messagebox.showerror('Import Failed', str(err), parent=self)
            self.status(str(err), error=True)
            return

        for item in imported:
            self.session_items.insert(0, item)
        self._refresh_session_tabs()
        self.refresh_history()
        msg = f'Imported {len(imported)} rows directly into MySQL purchases & inventory_batches!'
        self.batch_status.set(msg)
        self.status(msg)
        messagebox.showinfo('Import Complete', msg, parent=self)

    def _refresh_session_tabs(self):
        for tab_id in list(self.notebook.tabs()):
            if tab_id != str(self.history_tab):
                self.notebook.forget(tab_id)

        icons = {'Meats': '🥩 Meats', 'Vegetables': '🥬 Vegetables', 'Fruits': '🍓 Fruits', 'Seasonings': '🧂 Seasonings'}
        for cat in CATEGORIES:
            cat_rows = [r for r in self.session_items if r.get('category') == cat]
            if not cat_rows:
                continue
            tab = ttk.Frame(self.notebook)
            self.notebook.insert(0, tab, text=f"  {icons[cat]} ({len(cat_rows)})  ")
            cols = (('purchase_reference', 'Ref', 135), ('name', 'Ingredient', 140), ('qty', 'Qty', 75),
                    ('unit', 'Unit', 50), ('purchase_date', 'Purchase Date', 95), ('expiry_date', 'Expiry Date', 95),
                    ('supplier', 'Supplier', 135), ('unit_price', 'Unit Price', 85))
            tree = ttk.Treeview(tab, columns=[c[0] for c in cols], show='headings')
            for cid, title, w in cols:
                tree.heading(cid, text=title)
                tree.column(cid, width=w, anchor='w')
            for r in cat_rows:
                tree.insert('', 'end', values=(r['purchase_reference'], r['name'], r['qty'], r['unit'],
                                               r['purchase_date'], r['expiry_date'], r['supplier'], r.get('unit_price', 10.0)))
            tree.pack(fill='both', expand=True)
        if self.session_items:
            self.notebook.select(0)

    def refresh_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        try:
            rows = self.service.list_purchases(self.search_var.get())
        except RepositoryError as err:
            self.status(str(err), error=True)
            return
        for r in rows:
            self.history_tree.insert('', 'end', iid=str(r['purchase_id']), values=(
                r['purchase_reference'], str(r['purchase_date']), r['ingredient_name'], r['category_name'],
                r['purchased_quantity'], r['remaining_quantity'], r['unit'], r['actual_unit_price'],
                str(r['expiry_date']) if r['expiry_date'] else 'N/A', r['supplier_name']
            ))
        self.status(f'{len(rows)} purchase receipt(s) loaded from MySQL.')

    def _view_selected_purchase(self):
        sel = self.history_tree.selection()
        if not sel:
            return
        vals = self.history_tree.item(sel[0], 'values')
        fields = (
            ('purchase_reference', 'Purchase Reference'),
            ('purchase_date', 'Purchase Date'),
            ('ingredient_name', 'Ingredient'),
            ('category_name', 'Category'),
            ('purchased_quantity', 'Purchased Qty'),
            ('remaining_quantity', 'Remaining Qty'),
            ('unit', 'Unit'),
            ('actual_unit_price', 'Unit Price (CNY)'),
            ('expiry_date', 'Expiry Date'),
            ('supplier_name', 'Supplier'),
        )
        record = {k: v for (k, _), v in zip(fields, vals)}
        FormDialog(self, 'View Purchase Receipt', fields, values=record)