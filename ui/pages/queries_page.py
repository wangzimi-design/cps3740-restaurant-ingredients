import tkinter as tk
from tkinter import ttk

from repositories.base_repository import RepositoryError, ValidationError
from ui.theme import FONT_FAMILY, SPACING

PRESET_QUERIES = {
    'OP-01 (IN Operator)': "SELECT ingredient_id, ingredient_name, unit FROM ingredients WHERE unit IN ('kg', 'g') ORDER BY ingredient_id;",
    'OP-02 (BETWEEN Operator)': "SELECT purchase_reference, purchase_date, actual_unit_price FROM purchases WHERE actual_unit_price BETWEEN 10.00 AND 30.00;",
    'OP-03 (LIKE Operator)': "SELECT ingredient_id, ingredient_name FROM ingredients WHERE ingredient_name LIKE 'M%';",
    'SET-01 (UNION)': "SELECT i.ingredient_id, i.ingredient_name FROM ingredients i JOIN supplier_ingredients si USING (ingredient_id) GROUP BY i.ingredient_id, i.ingredient_name HAVING COUNT(*) > 1 UNION SELECT i.ingredient_id, i.ingredient_name FROM ingredients i JOIN supplier_ingredients si USING (ingredient_id) JOIN purchases p USING (supplier_ingredient_id) JOIN inventory_batches b USING (purchase_id) WHERE b.remaining_quantity > 0;",
    'SET-02 (INTERSECT)': "SELECT i.ingredient_id, i.ingredient_name FROM ingredients i JOIN supplier_ingredients si USING (ingredient_id) INTERSECT SELECT i.ingredient_id, i.ingredient_name FROM ingredients i JOIN supplier_ingredients si USING (ingredient_id) JOIN purchases p USING (supplier_ingredient_id) JOIN inventory_batches b USING (purchase_id) WHERE b.remaining_quantity > 0;",
    'SET-03 (EXCEPT / MINUS)': "SELECT ingredient_id, ingredient_name FROM ingredients EXCEPT SELECT DISTINCT i.ingredient_id, i.ingredient_name FROM ingredients i JOIN supplier_ingredients si USING (ingredient_id) JOIN purchases p USING (supplier_ingredient_id) JOIN inventory_batches b USING (purchase_id);",
    'JOIN-01 (INNER JOIN)': "SELECT p.purchase_reference, p.purchase_date, s.supplier_name, i.ingredient_name, p.purchased_quantity, b.remaining_quantity FROM purchases p INNER JOIN supplier_ingredients si USING (supplier_ingredient_id) INNER JOIN suppliers s USING (supplier_id) INNER JOIN ingredients i USING (ingredient_id) INNER JOIN inventory_batches b USING (purchase_id);",
    'JOIN-02 (LEFT OUTER JOIN)': "SELECT i.ingredient_id, i.ingredient_name, s.supplier_name, si.quoted_unit_price FROM ingredients i LEFT OUTER JOIN supplier_ingredients si USING (ingredient_id) LEFT OUTER JOIN suppliers s USING (supplier_id);",
    'JOIN-03 (RIGHT OUTER JOIN)': "SELECT s.supplier_id, s.supplier_name, p.purchase_reference, p.purchase_date FROM purchases p INNER JOIN supplier_ingredients si USING (supplier_ingredient_id) RIGHT OUTER JOIN suppliers s USING (supplier_id);",
    'NESTED-01 (Above Avg Price)': "SELECT supplier_ingredient_id, quoted_unit_price FROM supplier_ingredients WHERE quoted_unit_price > (SELECT AVG(quoted_unit_price) FROM supplier_ingredients);",
    'NESTED-02 (Suppliers Without Purchases)': "SELECT supplier_id, supplier_name FROM suppliers WHERE supplier_id NOT IN (SELECT DISTINCT si.supplier_id FROM supplier_ingredients si JOIN purchases p USING (supplier_ingredient_id));",
    'AGG-01 (GROUP BY + HAVING Stock)': "SELECT c.category_name, COUNT(b.batch_id) AS batches, SUM(b.remaining_quantity) AS total_qty FROM categories c JOIN ingredients i USING (category_id) JOIN supplier_ingredients si USING (ingredient_id) JOIN purchases p USING (supplier_ingredient_id) JOIN inventory_batches b USING (purchase_id) GROUP BY c.category_id, c.category_name HAVING COUNT(b.batch_id) >= 1;",
    'VIEW: Expired / Expiring Batches': "SELECT * FROM v_expired_or_expiring_batches;",
    'VIEW: Low Stock Ingredients': "SELECT * FROM v_low_stock_ingredients;",
}


class QueriesPage(ttk.Frame):
    def __init__(self, parent, inventory_service, status):
        super().__init__(parent)
        self.service = inventory_service
        self.status = status

        bar = ttk.Frame(self)
        bar.pack(fill='x', pady=(0, SPACING))
        ttk.Label(bar, text='Select Demo Query:').pack(side='left', padx=(0, SPACING))
        self.choice_var = tk.StringVar(self, value=list(PRESET_QUERIES.keys())[0])
        cb = ttk.Combobox(bar, textvariable=self.choice_var, values=list(PRESET_QUERIES.keys()), state='readonly', width=34)
        cb.pack(side='left', padx=(0, SPACING))
        cb.bind('<<ComboboxSelected>>', self._load_preset)
        ttk.Button(bar, text='▶ Run Query', style='Primary.TButton', command=self.run_query).pack(side='left')

        self.sql_text = tk.Text(self, height=5, font=('Courier', 10), bg='#FAFCF9', relief='solid', bd=1)
        self.sql_text.pack(fill='x', pady=(0, SPACING))
        self.sql_text.insert('1.0', PRESET_QUERIES[self.choice_var.get()])

        self.result_frame = ttk.Frame(self)
        self.result_frame.pack(fill='both', expand=True)
        self.tree = None

    def _load_preset(self, _e=None):
        self.sql_text.delete('1.0', 'end')
        self.sql_text.insert('1.0', PRESET_QUERIES[self.choice_var.get()])

    def run_query(self):
        sql = self.sql_text.get('1.0', 'end').strip()
        try:
            rows = self.service.run_select_query(sql)
        except (RepositoryError, ValidationError) as err:
            self.status(str(err), error=True)
            return

        if self.tree is not None:
            for w in self.result_frame.winfo_children():
                w.destroy()

        if not rows:
            ttk.Label(self.result_frame, text='Query returned 0 rows.', style='Muted.TLabel').pack(anchor='w')
            self.status('Query executed: 0 rows returned.')
            return

        cols = list(rows[0].keys())
        self.tree = ttk.Treeview(self.result_frame, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)
        for r in rows:
            self.tree.insert('', 'end', values=[r[c] if r[c] is not None else '' for c in cols])
        ys = ttk.Scrollbar(self.result_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=ys.set)
        self.tree.pack(side='left', fill='both', expand=True)
        ys.pack(side='right', fill='y')
        self.status(f'Query executed: {len(rows)} row(s) returned.')