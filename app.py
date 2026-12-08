import csv
import datetime as dt
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from config.settings import ConfigurationError, Settings
from database.connection import Database, DatabaseConnectionError
from repositories.base_repository import RepositoryError, ValidationError
from services.inventory_service import InventoryService
from services.procurement_service import ALLOWED_UNITS, ProcurementService


PALETTE = {
    "bg_main": "#F4F6F0",
    "bg_sidebar": "#283C33",
    "bg_side_active": "#385346",
    "bg_side_hover": "#31493E",
    "accent_mint": "#8FC1A9",
    "card_bg": "#FFFFFF",
    "card_border": "#DCE4D9",
    "primary": "#4A7C63",
    "primary_hover": "#3B6650",
    "soft_btn": "#EBF2EC",
    "soft_btn_fg": "#2D4D3D",
    "text_dark": "#223029",
    "text_muted": "#6B7C73",
    "input_bg": "#FAFCF9",
    "danger": "#C85A48",
    "danger_bg": "#FDF0ED",
    "warning": "#C88A2E",
    "warning_bg": "#FEF6E7",
    "success": "#3D7A5A",
    "success_bg": "#ECF6F0",
    "table_alt": "#F8FAF6",
    "table_sel": "#DCEBE2",
}

FONT_FAMILY = "Helvetica Neue" if sys.platform == "darwin" else "Segoe UI"
CATEGORIES = ["Meats", "Vegetables", "Fruits", "Seasonings"]

COLUMNS = [
    ("batch_id", "ID", 38),
    ("ingredient_name", "Ingredient", 130),
    ("category_name", "Category", 70),
    ("remaining_quantity", "Stock", 65),
    ("unit", "Unit", 42),
    ("reorder_level", "Min Stock", 65),
    ("purchase_date", "Purchase Date", 88),
    ("shelf_life", "Shelf Life", 65),
    ("expiry_date", "Expiry Date", 88),
    ("supplier_name", "Supplier", 130),
    ("actual_unit_price", "Price", 60),
    ("status", "Status Alert", 100),
]

SORT_MAP = {
    "Purchase Date (Newest)": "purchase_date_desc",
    "Purchase Date (Oldest)": "purchase_date_asc",
    "Stock Qty (Low to High)": "qty_asc",
    "Stock Qty (High to Low)": "qty_desc",
    "Expiry Date (Soonest)": "expiry_asc",
    "ID (Newest)": "id_desc",
}


def today_str(offset_days=0):
    return (dt.date.today() + dt.timedelta(days=offset_days)).strftime("%Y-%m-%d")


class FreshKitchenMySQLApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🌿 FreshPantry · Kitchen Freshness & Inventory (MySQL)")
        self.geometry("1380x860")
        self.minsize(1200, 760)
        self.configure(bg=PALETTE["bg_main"])

        try:
            self.settings = Settings.load()
            self.db = Database(self.settings)
            self.procurement = ProcurementService(self.db)
            self.inventory = InventoryService(self.db)
        except ConfigurationError as err:
            messagebox.showerror("Configuration Error", str(err))
            raise

        self.all_batches = []
        self.session_records = []
        self.selected_session_id = None
        self.current_page_key = "entry"

        self._setup_styles()
        self._build_layout()
        self._reload_mysql_data()
        self._switch_page("entry")

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=(FONT_FAMILY, 11), foreground=PALETTE["text_dark"])

        style.configure(
            "Primary.TButton", background=PALETTE["primary"], foreground="#FFFFFF",
            borderwidth=0, padding=(14, 7), font=(FONT_FAMILY, 11, "bold"),
        )
        style.map("Primary.TButton", background=[("active", PALETTE["primary_hover"])])

        style.configure(
            "Soft.TButton", background=PALETTE["soft_btn"], foreground=PALETTE["soft_btn_fg"],
            borderwidth=0, padding=(12, 7), font=(FONT_FAMILY, 11),
        )
        style.map("Soft.TButton", background=[("active", "#DAE8DD")])

        style.configure(
            "Danger.TButton", background=PALETTE["danger_bg"], foreground=PALETTE["danger"],
            borderwidth=0, padding=(12, 7), font=(FONT_FAMILY, 11),
        )
        style.map("Danger.TButton", background=[("active", "#FADBD5")])

        style.configure(
            "Fresh.TCombobox", fieldbackground=PALETTE["input_bg"], background="#EDF2EC",
            foreground=PALETTE["text_dark"], bordercolor=PALETTE["card_border"],
        )

        style.configure("Fresh.TNotebook", background=PALETTE["card_bg"], borderwidth=0)
        style.configure(
            "Fresh.TNotebook.Tab", background="#EEF2EC", foreground=PALETTE["text_muted"],
            padding=(16, 8), borderwidth=0, font=(FONT_FAMILY, 11),
        )
        style.map(
            "Fresh.TNotebook.Tab",
            background=[("selected", PALETTE["primary"]), ("active", "#E0E8DE")],
            foreground=[("selected", "#FFFFFF"), ("active", PALETTE["text_dark"])],
        )

        style.configure(
            "Fresh.Treeview", background="#FFFFFF", fieldbackground="#FFFFFF",
            foreground=PALETTE["text_dark"], rowheight=32, borderwidth=0, font=(FONT_FAMILY, 10),
        )
        style.configure(
            "Fresh.Treeview.Heading", background="#EDF2EC", foreground=PALETTE["text_dark"],
            relief="flat", padding=(6, 7), font=(FONT_FAMILY, 10, "bold"),
        )
        style.map(
            "Fresh.Treeview",
            background=[("selected", PALETTE["table_sel"])],
            foreground=[("selected", PALETTE["text_dark"])],
        )

    # ==========================================
    # Layout & Sidebar (Exact 7-item FreshPantry)
    # ==========================================
    def _build_layout(self):
        self.sidebar = tk.Frame(self, bg=PALETTE["bg_sidebar"], width=242)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        self.main_area = tk.Frame(self, bg=PALETTE["bg_main"])
        self.main_area.pack(side="right", fill="both", expand=True, padx=22, pady=18)

        self._build_top_header()

        self.content_holder = tk.Frame(self.main_area, bg=PALETTE["bg_main"])
        self.content_holder.pack(fill="both", expand=True)

        self.entry_page = tk.Frame(self.content_holder, bg=PALETTE["bg_main"])
        self.inventory_page = tk.Frame(self.content_holder, bg=PALETTE["bg_main"])

        self._build_entry_page()
        self._build_inventory_page()

    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=PALETTE["bg_sidebar"])
        brand.pack(fill="x", padx=20, pady=(24, 16))
        tk.Label(brand, text="🌿 FreshPantry", bg=PALETTE["bg_sidebar"], fg="#FFFFFF",
                 font=(FONT_FAMILY, 18, "bold"), anchor="w").pack(fill="x")
        tk.Label(brand, text="Kitchen Freshness & Procurement", bg=PALETTE["bg_sidebar"],
                 fg=PALETTE["accent_mint"], font=(FONT_FAMILY, 10), anchor="w").pack(fill="x", pady=(3, 0))

        tk.Frame(self.sidebar, bg="#395246", height=1).pack(fill="x", padx=18, pady=(0, 14))
        self.nav_widgets = {}

        def add_section_title(text):
            tk.Label(self.sidebar, text=text, bg=PALETTE["bg_sidebar"], fg="#8FA99B",
                     font=(FONT_FAMILY, 9, "bold"), anchor="w").pack(fill="x", padx=20, pady=(10, 5))

        def add_nav_item(key, icon, title, has_badge=False):
            row = tk.Frame(self.sidebar, bg=PALETTE["bg_sidebar"], cursor="hand2")
            row.pack(fill="x", padx=12, pady=2)
            bar = tk.Frame(row, bg=PALETTE["bg_sidebar"], width=4)
            bar.pack(side="left", fill="y", pady=4)
            lbl = tk.Label(row, text=f"  {icon}  {title}", bg=PALETTE["bg_sidebar"],
                           fg="#DCE7E0", font=(FONT_FAMILY, 11), anchor="w", pady=9)
            lbl.pack(side="left", fill="x", expand=True)

            badge = None
            if has_badge:
                badge = tk.Label(row, text="0", bg="#3C584B", fg="#FFFFFF",
                                 font=(FONT_FAMILY, 9, "bold"), padx=7, pady=1)
                badge.pack(side="right", padx=(0, 10))

            self.nav_widgets[key] = {"row": row, "bar": bar, "lbl": lbl, "badge": badge}
            targets = [row, bar, lbl] + ([badge] if badge else [])
            for w in targets:
                w.bind("<Button-1>", lambda _e, k=key: self._switch_page(k))
                w.bind("<Enter>", lambda _e, k=key: self._set_nav_bg(k, PALETTE["bg_side_hover"]) if self.current_page_key != k else None)
                w.bind("<Leave>", lambda _e, k=key: self._set_nav_bg(k, PALETTE["bg_sidebar"]) if self.current_page_key != k else None)

        add_section_title("PROCUREMENT ENTRY")
        add_nav_item("entry", "📝", "Wholesale Entry")

        add_section_title("INVENTORY BY CATEGORY")
        add_nav_item("Meats", "🥩", "Meats Inventory")
        add_nav_item("Vegetables", "🥬", "Vegetables Inventory")
        add_nav_item("Fruits", "🍓", "Fruits Inventory")
        add_nav_item("Seasonings", "🧂", "Seasonings Inventory")

        add_section_title("REAL-TIME ALERTS")
        add_nav_item("expired", "⏰", "Expired / Expiring", has_badge=True)
        add_nav_item("low_stock", "📉", "Low Stock Alerts", has_badge=True)

        bottom = tk.Frame(self.sidebar, bg="#21332B", padx=14, pady=12)
        bottom.pack(side="bottom", fill="x", padx=14, pady=16)
        tk.Label(bottom, text=f"● MySQL: {self.settings.database}", bg="#21332B",
                 fg=PALETTE["accent_mint"], font=(FONT_FAMILY, 9, "bold"), anchor="w").pack(fill="x")
        tk.Label(bottom, text="Live-synced with MySQL Workbench.\nDifferent dates create new batches.",
                 bg="#21332B", fg="#AFC2B7", font=(FONT_FAMILY, 9), justify="left", anchor="w").pack(fill="x", pady=(3, 8))

        sync_lbl = tk.Label(bottom, text="🔄 Sync from MySQL", bg="#31493E", fg="#DCE7E0",
                            font=(FONT_FAMILY, 9), pady=5, cursor="hand2")
        sync_lbl.pack(fill="x")
        sync_lbl.bind("<Button-1>", lambda _e: self._manual_sync())

    def _set_nav_bg(self, key, bg_color, active=False):
        item = self.nav_widgets[key]
        item["row"].configure(bg=bg_color)
        item["lbl"].configure(
            bg=bg_color, fg="#FFFFFF" if active else "#DCE7E0",
            font=(FONT_FAMILY, 11, "bold") if active else (FONT_FAMILY, 11),
        )
        item["bar"].configure(bg=PALETTE["accent_mint"] if active else bg_color)

    def _switch_page(self, key):
        self.current_page_key = key
        for k in self.nav_widgets:
            self._set_nav_bg(k, PALETTE["bg_side_active"] if k == key else PALETTE["bg_sidebar"], active=(k == key))

        self.entry_page.pack_forget()
        self.inventory_page.pack_forget()

        if key == "entry":
            self.header_title_var.set("Wholesale Ingredient Entry")
            self.header_sub_var.set("Single entry point: writes to MySQL purchases & batches; bottom shows current wholesale session only")
            self.entry_page.pack(fill="both", expand=True)
            self._refresh_wholesale_tabs()
        else:
            meta = {
                "Meats": ("🥩 Meats Stock Inventory", "All meat batches in MySQL (separated by date), with sorting & usage deduction"),
                "Vegetables": ("🥬 Vegetables Stock Inventory", "All vegetable batches in MySQL (separated by date), with sorting & usage deduction"),
                "Fruits": ("🍓 Fruits Stock Inventory", "All fruit batches in MySQL (separated by date), with sorting & usage deduction"),
                "Seasonings": ("🧂 Seasonings Stock Inventory", "All seasoning batches in MySQL (separated by date), with sorting & usage deduction"),
                "expired": ("⏰ Expired & Expiring Soon", "All MySQL batches already expired or expiring within 3 days"),
                "low_stock": ("📉 Low Stock Alert List", "All MySQL batches at or below minimum stock threshold requiring restock"),
            }
            t, sub = meta[key]
            self.header_title_var.set(t)
            self.header_sub_var.set(sub)
            self.inv_card_title_var.set(f"{t} Details")
            self.inv_search_var.set("")
            self.inventory_page.pack(fill="both", expand=True)
            self._refresh_inventory_table()

        self._refresh_kpi_and_badges()

    # ==========================================
    # Header & Dynamic KPI Cards
    # ==========================================
    def _build_top_header(self):
        header = tk.Frame(self.main_area, bg=PALETTE["bg_main"])
        header.pack(fill="x", pady=(0, 12))

        left = tk.Frame(header, bg=PALETTE["bg_main"])
        left.pack(side="left")
        self.header_title_var = tk.StringVar()
        self.header_sub_var = tk.StringVar()
        tk.Label(left, textvariable=self.header_title_var, bg=PALETTE["bg_main"],
                 fg=PALETTE["text_dark"], font=(FONT_FAMILY, 18, "bold")).pack(anchor="w")
        tk.Label(left, textvariable=self.header_sub_var, bg=PALETTE["bg_main"],
                 fg=PALETTE["text_muted"], font=(FONT_FAMILY, 10)).pack(anchor="w", pady=(2, 0))

        kpi_box = tk.Frame(header, bg=PALETTE["bg_main"])
        kpi_box.pack(side="right")

        self.kpi_t1 = tk.StringVar(value="Total Stock Batches")
        self.kpi_t2 = tk.StringVar(value="Expired / Expiring")
        self.kpi_t3 = tk.StringVar(value="Low Stock")
        self.kpi_v1 = tk.StringVar(value="0")
        self.kpi_v2 = tk.StringVar(value="0")
        self.kpi_v3 = tk.StringVar(value="0")

        self._make_kpi_pill(kpi_box, self.kpi_t1, self.kpi_v1, PALETTE["success_bg"], PALETTE["success"])
        self._make_kpi_pill(kpi_box, self.kpi_t2, self.kpi_v2, PALETTE["danger_bg"], PALETTE["danger"])
        self._make_kpi_pill(kpi_box, self.kpi_t3, self.kpi_v3, PALETTE["warning_bg"], PALETTE["warning"])

    def _make_kpi_pill(self, parent, title_var, value_var, bg, fg):
        pill = tk.Frame(parent, bg=bg, padx=14, pady=6, highlightbackground=PALETTE["card_border"], highlightthickness=1)
        pill.pack(side="left", padx=(8, 0))
        tk.Label(pill, textvariable=title_var, bg=bg, fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)).pack()
        tk.Label(pill, textvariable=value_var, bg=bg, fg=fg, font=(FONT_FAMILY, 14, "bold")).pack()

    def _make_card(self, parent):
        return tk.Frame(parent, bg=PALETTE["card_bg"], highlightbackground=PALETTE["card_border"],
                        highlightthickness=1, padx=18, pady=14)

    # ==========================================
    # Page 1: Wholesale Entry (Single + Excel)
    # ==========================================
    def _build_entry_page(self):
        entry_card = self._make_card(self.entry_page)
        entry_card.pack(fill="x", pady=(0, 14))

        top_bar = tk.Frame(entry_card, bg=PALETTE["card_bg"])
        top_bar.pack(fill="x", pady=(0, 10))
        tk.Label(top_bar, text="🌱 Ingredient Entry System", bg=PALETTE["card_bg"],
                 fg=PALETTE["text_dark"], font=(FONT_FAMILY, 13, "bold")).pack(side="left")

        mode_frame = tk.Frame(top_bar, bg=PALETTE["card_bg"])
        mode_frame.pack(side="right")
        self.btn_mode_single = ttk.Button(mode_frame, text="✏️ Single Entry", style="Primary.TButton",
                                          command=lambda: self._switch_entry_mode("single"))
        self.btn_mode_single.pack(side="left", padx=(0, 6))
        self.btn_mode_batch = ttk.Button(mode_frame, text="📊 Excel / CSV Batch Import", style="Soft.TButton",
                                         command=lambda: self._switch_entry_mode("batch"))
        self.btn_mode_batch.pack(side="left")

        self.entry_container = tk.Frame(entry_card, bg=PALETTE["card_bg"])
        self.entry_container.pack(fill="x")

        self._build_single_entry_panel()
        self._build_batch_entry_panel()
        self._switch_entry_mode("single")

        bottom_card = self._make_card(self.entry_page)
        bottom_card.pack(fill="both", expand=True)

        b_bar = tk.Frame(bottom_card, bg=PALETTE["card_bg"])
        b_bar.pack(fill="x", pady=(0, 8))
        tk.Label(b_bar, text="🧾 Current Wholesale Batch (Synced live with MySQL)",
                 bg=PALETTE["card_bg"], fg=PALETTE["text_dark"], font=(FONT_FAMILY, 13, "bold")).pack(side="left")
        self.session_count_var = tk.StringVar(value="0 batches entered this session")
        tk.Label(b_bar, textvariable=self.session_count_var, bg=PALETTE["card_bg"],
                 fg=PALETTE["primary"], font=(FONT_FAMILY, 10, "bold")).pack(side="right")

        self.wholesale_body = tk.Frame(bottom_card, bg=PALETTE["card_bg"])
        self.wholesale_body.pack(fill="both", expand=True)

        self.wholesale_empty_frame = tk.Frame(
            self.wholesale_body, bg="#F8FAF6",
            highlightbackground=PALETTE["card_border"], highlightthickness=1,
        )
        tk.Label(
            self.wholesale_empty_frame,
            text="🌿 No ingredients entered in this wholesale session yet\n\nUse Single Entry or Excel / CSV Batch Import above.\nEntered items appear here by category (Meats / Vegetables / Fruits / Seasonings) and write directly to MySQL.",
            bg="#F8FAF6", fg=PALETTE["text_muted"], font=(FONT_FAMILY, 11), justify="center",
        ).pack(expand=True, pady=50)

        self.wholesale_notebook = ttk.Notebook(self.wholesale_body, style="Fresh.TNotebook")

    def _build_single_entry_panel(self):
        self.single_panel = tk.Frame(self.entry_container, bg=PALETTE["card_bg"])
        self.var_name = tk.StringVar()
        self.var_category = tk.StringVar(value=CATEGORIES[0])
        self.var_qty = tk.StringVar(value="10")
        self.var_unit = tk.StringVar(value="kg")
        self.var_min_stock = tk.StringVar(value="5")
        self.var_purchase_date = tk.StringVar(value=today_str(0))
        self.var_shelf_life = tk.StringVar(value="7")
        self.var_expiry_date = tk.StringVar(value=today_str(7))
        self.var_supplier = tk.StringVar()
        self.var_price = tk.StringVar(value="10.00")

        self.var_purchase_date.trace_add("write", self._auto_calc_expiry)
        self.var_shelf_life.trace_add("write", self._auto_calc_expiry)

        grid = tk.Frame(self.single_panel, bg=PALETTE["card_bg"])
        grid.pack(fill="x")
        for c in range(5):
            grid.columnconfigure(c, weight=1)

        def add_field(row, col, label_text, widget_fn):
            cell = tk.Frame(grid, bg=PALETTE["card_bg"])
            cell.grid(row=row, column=col, sticky="ew", padx=6, pady=4)
            tk.Label(cell, text=label_text, bg=PALETTE["card_bg"], fg=PALETTE["text_muted"],
                     font=(FONT_FAMILY, 9, "bold"), anchor="w").pack(fill="x")
            w = widget_fn(cell)
            w.pack(fill="x", pady=(2, 0))

        def make_entry(parent, var):
            return tk.Entry(parent, textvariable=var, bg=PALETTE["input_bg"], fg=PALETTE["text_dark"],
                            relief="solid", bd=1, highlightthickness=0, font=(FONT_FAMILY, 10))

        add_field(0, 0, "Ingredient Name *", lambda p: make_entry(p, self.var_name))
        add_field(0, 1, "Category *", lambda p: ttk.Combobox(p, textvariable=self.var_category, values=CATEGORIES, state="readonly", style="Fresh.TCombobox"))
        add_field(0, 2, "Quantity *", lambda p: make_entry(p, self.var_qty))
        add_field(0, 3, "Unit (kg/g/L/ml/pcs) *", lambda p: ttk.Combobox(p, textvariable=self.var_unit, values=ALLOWED_UNITS, state="readonly", style="Fresh.TCombobox"))
        add_field(0, 4, "Min Stock Alert *", lambda p: make_entry(p, self.var_min_stock))

        add_field(1, 0, "Purchase Date (YYYY-MM-DD)", lambda p: make_entry(p, self.var_purchase_date))
        add_field(1, 1, "Shelf Life (Days)", lambda p: make_entry(p, self.var_shelf_life))
        add_field(1, 2, "Expiry Date (Auto / Editable)", lambda p: make_entry(p, self.var_expiry_date))
        add_field(1, 3, "Supplier *", lambda p: make_entry(p, self.var_supplier))
        add_field(1, 4, "Unit Price (CNY) *", lambda p: make_entry(p, self.var_price))

        btn_row = tk.Frame(self.single_panel, bg=PALETTE["card_bg"])
        btn_row.pack(fill="x", pady=(10, 0), padx=6)
        self.edit_hint_var = tk.StringVar(value="Writes directly to MySQL; MySQL trigger automatically creates the inventory batch")
        tk.Label(btn_row, textvariable=self.edit_hint_var, bg=PALETTE["card_bg"],
                 fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)).pack(side="left")

        ttk.Button(btn_row, text="🧹 Clear", style="Soft.TButton", command=self._clear_form).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="🗑️ Remove Selected", style="Danger.TButton", command=self._delete_session_selected).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="🔄 Update Selected", style="Soft.TButton", command=self._update_session_selected).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="✨ Add to Stock", style="Primary.TButton", command=self._add_record).pack(side="right")

    def _build_batch_entry_panel(self):
        self.batch_panel = tk.Frame(self.entry_container, bg="#F8FAF6", padx=18, pady=16,
                                    highlightbackground=PALETTE["card_border"], highlightthickness=1)
        tk.Label(self.batch_panel, text="Batch Import Procurement Sheet into MySQL (Meats / Vegetables / Fruits / Seasonings)",
                 bg="#F8FAF6", fg=PALETTE["text_dark"], font=(FONT_FAMILY, 11, "bold")).pack(anchor="w")
        tk.Label(self.batch_panel,
                 text="Columns: Ingredient Name, Category, Quantity, Unit, Min Stock, Purchase Date, Shelf Life (Days), Expiry Date, Supplier, Unit Price  |  Supports .xlsx & .csv",
                 bg="#F8FAF6", fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)).pack(anchor="w", pady=(4, 12))

        btns = tk.Frame(self.batch_panel, bg="#F8FAF6")
        btns.pack(fill="x")
        ttk.Button(btns, text="📥 Download CSV Template", style="Soft.TButton", command=self._export_template).pack(side="left", padx=(0, 10))
        ttk.Button(btns, text="📂 Select Excel / CSV File", style="Primary.TButton", command=self._import_file).pack(side="left")

        self.batch_status_var = tk.StringVar(value="No batch file imported yet")
        tk.Label(btns, textvariable=self.batch_status_var, bg="#F8FAF6", fg=PALETTE["primary"],
                 font=(FONT_FAMILY, 10)).pack(side="left", padx=14)

    def _switch_entry_mode(self, mode):
        self.single_panel.pack_forget()
        self.batch_panel.pack_forget()
        if mode == "single":
            self.single_panel.pack(fill="x")
            self.btn_mode_single.configure(style="Primary.TButton")
            self.btn_mode_batch.configure(style="Soft.TButton")
        else:
            self.batch_panel.pack(fill="x")
            self.btn_mode_single.configure(style="Soft.TButton")
            self.btn_mode_batch.configure(style="Primary.TButton")

    # ==========================================
    # Pages 2-7: Category & Alert Inventory Views
    # ==========================================
    def _build_inventory_page(self):
        card = self._make_card(self.inventory_page)
        card.pack(fill="both", expand=True)

        toolbar = tk.Frame(card, bg=PALETTE["card_bg"])
        toolbar.pack(fill="x", pady=(0, 10))
        self.inv_card_title_var = tk.StringVar()
        tk.Label(toolbar, textvariable=self.inv_card_title_var, bg=PALETTE["card_bg"],
                 fg=PALETTE["text_dark"], font=(FONT_FAMILY, 13, "bold")).pack(side="left")

        controls = tk.Frame(toolbar, bg=PALETTE["card_bg"])
        controls.pack(side="right")
        tk.Label(controls, text="Sort:", bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 10)).pack(side="left")
        self.sort_var = tk.StringVar(value="Purchase Date (Newest)")
        sort_cb = ttk.Combobox(controls, textvariable=self.sort_var, values=list(SORT_MAP.keys()),
                               state="readonly", width=21, style="Fresh.TCombobox")
        sort_cb.pack(side="left", padx=(4, 12))
        sort_cb.bind("<<ComboboxSelected>>", lambda _e: self._refresh_inventory_table())

        tk.Label(controls, text="🔍 Search:", bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 10)).pack(side="left")
        self.inv_search_var = tk.StringVar()
        self.inv_search_var.trace_add("write", lambda *_: self._refresh_inventory_table())
        tk.Entry(controls, textvariable=self.inv_search_var, width=18, bg=PALETTE["input_bg"],
                 fg=PALETTE["text_dark"], relief="solid", bd=1, font=(FONT_FAMILY, 10)).pack(side="left", padx=(4, 12))

        ttk.Button(controls, text="➖ Use / Deduct", style="Soft.TButton", command=self._consume_inventory_selected).pack(side="left", padx=(0, 6))
        ttk.Button(controls, text="🗑️ Delete", style="Danger.TButton", command=self._delete_inventory_selected).pack(side="left")

        self.inv_tree = self._create_treeview(card, on_select=None)

    def _create_treeview(self, parent, on_select=None):
        container = tk.Frame(parent, bg="#FFFFFF", highlightbackground=PALETTE["card_border"], highlightthickness=1)
        container.pack(fill="both", expand=True)

        tree = ttk.Treeview(container, columns=[c[0] for c in COLUMNS], show="headings", style="Fresh.Treeview")
        
        # 弹性列设置：重点列拉伸填充空白
        stretchable = {"ingredient_name", "supplier_name", "status"}
        for col_id, col_title, col_w in COLUMNS:
            tree.heading(col_id, text=col_title)
            anchor = "center" if col_id in ("batch_id", "remaining_quantity", "unit", "reorder_level", "purchase_date", "shelf_life", "expiry_date", "actual_unit_price", "status") else "w"
            is_stretch = col_id in stretchable
            # 给弹性的列适当的加权基准宽度
            base_w = col_w if not is_stretch else int(col_w * 1.3)
            tree.column(col_id, width=base_w, anchor=anchor, minwidth=50, stretch=is_stretch)

        tree.tag_configure("expired", background=PALETTE["danger_bg"], foreground=PALETTE["danger"])
        tree.tag_configure("expiring", background="#FFF8EC", foreground="#A66A14")
        tree.tag_configure("low", background=PALETTE["warning_bg"], foreground=PALETTE["warning"])
        tree.tag_configure("even", background=PALETTE["table_alt"])
        tree.tag_configure("odd", background="#FFFFFF")

        ys = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=ys.set)
        
        # 直接使用 pack 布局，让树表和垂直滚动条完美契合，彻底去除多余的底部横条和右侧死角
        ys.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        
        if on_select:
            tree.bind("<<TreeviewSelect>>", on_select)
        return tree

    # ==========================================
    # MySQL Reload, KPI & Tab Refresh
    # ==========================================
    def _reload_mysql_data(self):
        try:
            self.all_batches = self.inventory.list_batches(sort_by="purchase_date_desc")
        except (RepositoryError, DatabaseConnectionError) as err:
            messagebox.showerror("MySQL Connection Error", str(err))
            self.all_batches = []

    def _manual_sync(self):
        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._refresh_inventory_table()

    def _refresh_kpi_and_badges(self):
        all_exp = sum(1 for r in self.all_batches if r["is_expiring"])
        all_low = sum(1 for r in self.all_batches if r["is_low"])
        self.nav_widgets["expired"]["badge"].configure(text=str(all_exp))
        self.nav_widgets["low_stock"]["badge"].configure(text=str(all_low))

        key = self.current_page_key
        if key == "entry":
            t1, t2, t3 = "Total Stock Batches", "Expired / Expiring", "Low Stock"
            scope = self.all_batches
        elif key in CATEGORIES:
            t1, t2, t3 = f"{key} Batches", f"{key} Exp / Soon", f"{key} Low Stock"
            scope = [r for r in self.all_batches if r["category_name"] == key]
        elif key == "expired":
            t1, t2, t3 = "Exp / Soon Batches", "Expired / Expiring", "Also Low Stock"
            scope = [r for r in self.all_batches if r["is_expiring"]]
        else:
            t1, t2, t3 = "Low Stock Batches", "Also Exp / Soon", "Low Stock"
            scope = [r for r in self.all_batches if r["is_low"]]

        self.kpi_t1.set(t1)
        self.kpi_t2.set(t2)
        self.kpi_t3.set(t3)
        self.kpi_v1.set(str(len(scope)))
        self.kpi_v2.set(str(sum(1 for r in scope if r["is_expiring"])))
        self.kpi_v3.set(str(sum(1 for r in scope if r["is_low"])))

    def _refresh_wholesale_tabs(self):
        n = len(self.session_records)
        self.session_count_var.set(f"{n} batch{'es' if n != 1 else ''} entered this session")
        for tab_id in self.wholesale_notebook.tabs():
            self.wholesale_notebook.forget(tab_id)

        icons = {"Meats": "🥩 Meats", "Vegetables": "🥬 Vegetables", "Fruits": "🍓 Fruits", "Seasonings": "🧂 Seasonings"}
        present_cats = [c for c in CATEGORIES if any(r["category"] == c for r in self.session_records)]

        if not present_cats:
            self.wholesale_notebook.pack_forget()
            self.wholesale_empty_frame.pack(fill="both", expand=True)
            return

        self.wholesale_empty_frame.pack_forget()
        self.wholesale_notebook.pack(fill="both", expand=True)

        for cat in present_cats:
            cat_rows = [r for r in self.session_records if r["category"] == cat]
            tab_frame = tk.Frame(self.wholesale_notebook, bg="#FFFFFF", pady=6)
            self.wholesale_notebook.add(tab_frame, text=f"  {icons[cat]} ({len(cat_rows)})  ")
            tree = self._create_treeview(tab_frame, on_select=self._on_session_tree_select)
            for idx, r in enumerate(cat_rows):
                live = next((b for b in self.all_batches if b["batch_id"] == r["batch_id"]), None)
                if live:
                    qty_disp = f"{r['qty']} (Tot {live['remaining_quantity']})" if float(live["remaining_quantity"]) != float(r["qty"]) else str(r["qty"])
                    status, tag = live["status"], live["tag"]
                    min_s, p_d, s_l, e_d, sup, prc, unit = (
                        live["reorder_level"], live["purchase_date"], live["shelf_life"],
                        live["expiry_date"], live["supplier_name"], live["actual_unit_price"], live["unit"],
                    )
                else:
                    qty_disp, status, tag = str(r["qty"]), "Saved", "normal"
                    min_s, p_d, s_l, e_d, sup, prc, unit = (
                        r["min_stock"], r["purchase_date"], r["shelf_life"],
                        r["expiry_date"], r["supplier"], r["unit_price"], r["unit"],
                    )
                row_tag = tag if tag != "normal" else ("even" if idx % 2 == 0 else "odd")
                tree.insert("", "end", values=(
                    r["batch_id"], r["name"], r["category"], qty_disp, unit,
                    min_s, p_d, s_l, e_d, sup, prc, status
                ), tags=(row_tag,))

    def _refresh_inventory_table(self):
        if self.current_page_key == "entry":
            return
        for item in self.inv_tree.get_children():
            self.inv_tree.delete(item)

        key = self.current_page_key
        cat_f = key if key in CATEGORIES else "ALL"
        alert_f = "EXPIRED" if key == "expired" else ("LOW_STOCK" if key == "low_stock" else "ALL")
        sort_key = SORT_MAP.get(self.sort_var.get(), "purchase_date_desc")

        try:
            rows = self.inventory.list_batches(
                category_filter=cat_f, alert_filter=alert_f,
                search=self.inv_search_var.get(), sort_by=sort_key,
            )
        except RepositoryError as err:
            messagebox.showerror("Load Error", str(err))
            return

        for idx, r in enumerate(rows):
            row_tag = r["tag"] if r["tag"] != "normal" else ("even" if idx % 2 == 0 else "odd")
            self.inv_tree.insert("", "end", values=(
                r["batch_id"], r["ingredient_name"], r["category_name"], r["remaining_quantity"],
                r["unit"], r["reorder_level"], r["purchase_date"], r["shelf_life"],
                r["expiry_date"], r["supplier_name"], r["actual_unit_price"], r["status"]
            ), tags=(row_tag,))

    # ==========================================
    # CRUD & Import Actions (Backed by MySQL)
    # ==========================================
    def _auto_calc_expiry(self, *_):
        try:
            p_date = dt.datetime.strptime(self.var_purchase_date.get().strip(), "%Y-%m-%d").date()
            days = int(self.var_shelf_life.get().strip())
            self.var_expiry_date.set((p_date + dt.timedelta(days=days)).strftime("%Y-%m-%d"))
        except ValueError:
            pass

    def _collect_form_data(self):
        name = self.var_name.get().strip()
        supplier = self.var_supplier.get().strip()
        if not name or not supplier:
            messagebox.showwarning("Missing Fields", "Please fill in Ingredient Name and Supplier.")
            return None
        try:
            qty = float(self.var_qty.get().strip())
            min_stock = float(self.var_min_stock.get().strip())
            shelf_life = int(self.var_shelf_life.get().strip())
            unit_price = float(self.var_price.get().strip())
            if qty <= 0 or min_stock < 0 or unit_price < 0:
                raise ValueError
            dt.datetime.strptime(self.var_purchase_date.get().strip(), "%Y-%m-%d")
            dt.datetime.strptime(self.var_expiry_date.get().strip(), "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Invalid Format", "Check Quantity (>0), Min Stock (>=0), Price (>=0), Shelf Life, and YYYY-MM-DD dates.")
            return None

        return {
            "name": name, "category": self.var_category.get(), "qty": round(qty, 2),
            "unit": self.var_unit.get().strip() or "kg", "min_stock": round(min_stock, 2),
            "purchase_date": self.var_purchase_date.get().strip(), "shelf_life": shelf_life,
            "expiry_date": self.var_expiry_date.get().strip(), "supplier": supplier,
            "unit_price": round(unit_price, 2),
        }

    def _upsert_session(self, item):
        existing = next((x for x in self.session_records if x["batch_id"] == item["batch_id"]), None)
        if existing:
            existing["qty"] = round(float(existing["qty"]) + float(item["qty"]), 2)
            existing["min_stock"] = item["min_stock"]
            existing["unit_price"] = item["unit_price"]
        else:
            self.session_records.insert(0, dict(item))

    def _add_record(self):
        data = self._collect_form_data()
        if not data:
            return
        try:
            res = self.procurement.record_wholesale_entry(data)
        except (RepositoryError, ValidationError) as err:
            messagebox.showwarning("MySQL Entry Error", str(err))
            return

        data.update(res)
        self._upsert_session(data)
        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._clear_form()
        action = "Merged into" if res["merged"] else "Saved new"
        self.edit_hint_var.set(f"✅ {action} MySQL batch #{res['batch_id']} ({res['purchase_reference']}); synced to Workbench!")

    def _on_session_tree_select(self, event):
        sel = event.widget.selection()
        if not sel:
            return
        vals = event.widget.item(sel[0], "values")
        if not vals:
            return
        bid = int(vals[0])
        rec = next((r for r in self.session_records if r["batch_id"] == bid), None)
        if not rec:
            return
        self.selected_session_id = bid
        self.var_name.set(rec["name"])
        self.var_category.set(rec["category"])
        self.var_qty.set(str(rec["qty"]))
        self.var_unit.set(rec["unit"])
        self.var_min_stock.set(str(rec["min_stock"]))
        self.var_purchase_date.set(rec["purchase_date"])
        self.var_shelf_life.set(str(rec["shelf_life"]))
        self.var_expiry_date.set(rec["expiry_date"])
        self.var_supplier.set(rec["supplier"])
        self.var_price.set(str(rec["unit_price"]))
        self.edit_hint_var.set(f"Editing session batch #{bid}: {rec['name']}")
        self._switch_entry_mode("single")

    def _rollback_session_qty(self, batch_id, qty_to_remove):
        live = next((b for b in self.all_batches if b["batch_id"] == batch_id), None)
        if not live:
            return
        curr_rem = float(live["remaining_quantity"])
        rem_to_deduct = float(qty_to_remove)
        try:
            with self.db.cursor(write=True) as cur:
                if curr_rem <= rem_to_deduct:
                    cur.execute("DELETE FROM inventory_batches WHERE batch_id = %s", (batch_id,))
                    cur.execute("DELETE FROM purchases WHERE purchase_id = %s", (live["purchase_id"],))
                else:
                    cur.execute("UPDATE inventory_batches SET remaining_quantity = remaining_quantity - %s WHERE batch_id = %s",
                                (rem_to_deduct, batch_id))
                    cur.execute("UPDATE purchases SET purchased_quantity = GREATEST(0.001, purchased_quantity - %s) WHERE purchase_id = %s",
                                (rem_to_deduct, live["purchase_id"]))
        except Exception as err:
            raise RuntimeError(f"Database sync error: {err}")

    def _update_session_selected(self):
        if self.selected_session_id is None:
            messagebox.showinfo("No Selection", "Click a row in the bottom table before updating.")
            return
        data = self._collect_form_data()
        if not data:
            return
        s_rec = next((r for r in self.session_records if r["batch_id"] == self.selected_session_id), None)
        if not s_rec:
            return
        try:
            self._rollback_session_qty(s_rec["batch_id"], s_rec["qty"])
            res = self.procurement.record_wholesale_entry(data)
            self.session_records = [r for r in self.session_records if r["batch_id"] != self.selected_session_id]
            data.update(res)
            self._upsert_session(data)
        except Exception as err:
            messagebox.showerror("Update Failed", str(err))
            return

        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._clear_form()

    def _delete_session_selected(self):
        if self.selected_session_id is None:
            messagebox.showinfo("No Selection", "Click a row in the bottom table before removing.")
            return
        s_rec = next((r for r in self.session_records if r["batch_id"] == self.selected_session_id), None)
        if not s_rec:
            return
        try:
            self._rollback_session_qty(s_rec["batch_id"], s_rec["qty"])
        except Exception as err:
            messagebox.showerror("Remove Failed", str(err))
            return
        self.session_records = [r for r in self.session_records if r["batch_id"] != self.selected_session_id]
        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._clear_form()

    def _clear_form(self):
        self.selected_session_id = None
        self.var_name.set("")
        self.var_qty.set("10")
        self.var_min_stock.set("5")
        self.var_purchase_date.set(today_str(0))
        self.var_shelf_life.set("7")
        self.var_supplier.set("")
        self.var_price.set("10.00")
        self.edit_hint_var.set("Writes directly to MySQL; MySQL trigger automatically creates the inventory batch")

    def _consume_inventory_selected(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Select an ingredient row to deduct stock from.")
            return
        vals = self.inv_tree.item(sel[0], "values")
        bid, name, current, unit = int(vals[0]), vals[1], float(vals[3]), vals[4]
        if current <= 0:
            messagebox.showwarning("Empty Stock", "This batch already has 0 remaining.")
            return
        amount = simpledialog.askfloat(
            "Use / Deduct Stock",
            f"Ingredient: {name} (Batch #{bid}, Current: {current} {unit})\nEnter quantity used:",
            minvalue=0.001, maxvalue=current, parent=self,
        )
        if amount is None:
            return
        try:
            self.inventory.consume_batch(bid, amount)
        except (RepositoryError, ValidationError) as err:
            messagebox.showerror("Deduct Failed", str(err))
            return
        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_inventory_table()

    def _delete_inventory_selected(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Select a record to delete.")
            return
        bid = int(self.inv_tree.item(sel[0], "values")[0])
        if not messagebox.askyesno("Confirm Delete", f"Delete batch #{bid} from MySQL?"):
            return
        try:
            self.inventory.delete_batch(bid)
        except RepositoryError as err:
            messagebox.showerror("Delete Failed", str(err))
            return
        self.session_records = [r for r in self.session_records if r["batch_id"] != bid]
        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_inventory_table()

    def _export_template(self):
        path = filedialog.asksaveasfilename(title="Save CSV Template", defaultextension=".csv",
                                           initialfile="ingredient_import_template.csv", filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        headers = ["Ingredient Name", "Category", "Quantity", "Unit", "Min Stock", "Purchase Date", "Shelf Life (Days)", "Expiry Date", "Supplier", "Unit Price"]
        rows = [
            ["Free-Range Chicken", "Meats", "2", "pcs", "4", today_str(-1), "5", today_str(4), "Green Valley Farm", "28.50"],
            ["Free-Range Chicken", "Meats", "3", "pcs", "4", today_str(0), "5", today_str(5), "Green Valley Farm", "28.50"],
            ["Organic Tomatoes", "Vegetables", "2", "kg", "5", today_str(-2), "5", today_str(3), "Morning Dew Greens", "6.80"],
            ["Shine Muscat Grapes", "Fruits", "8", "kg", "3", today_str(0), "5", today_str(5), "Orchard Fresh Co.", "18.00"],
            ["Sichuan Peppercorns", "Seasonings", "3", "kg", "2", today_str(-40), "30", today_str(-10), "Spice Route Trading", "35.00"],
        ]
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)
        messagebox.showinfo("Template Saved", f"CSV template saved to:\n{path}")

    def _import_file(self):
        path = filedialog.askopenfilename(title="Select Batch Import File", filetypes=[("Excel / CSV Files", "*.xlsx *.csv")])
        if not path:
            return
        try:
            imported = self.procurement.import_batch_file(path)
        except Exception as err:
            messagebox.showerror("Import Failed", str(err))
            return

        for item in imported:
            self._upsert_session(item)
        self._reload_mysql_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        msg = f"✅ Imported {len(imported)} rows directly into MySQL & synced to all tables!"
        self.batch_status_var.set(msg)
        messagebox.showinfo("Import Complete", msg)


if __name__ == "__main__":
    app = FreshKitchenMySQLApp()
    app.mainloop()
def create_application(root=None):
    return FreshKitchenMySQLApp()
