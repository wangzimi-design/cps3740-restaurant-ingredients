import csv
import datetime as dt
import json
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


# ==========================================
# Botanical Sage & Cream Color Palette
# ==========================================
PALETTE = {
    "bg_main": "#F4F6F0",        # Warm Oat Mist
    "bg_sidebar": "#283C33",     # Deep Forest Sage
    "bg_side_active": "#385346", # Active Sidebar Item
    "bg_side_hover": "#31493E",  # Hover Sidebar Item
    "accent_mint": "#8FC1A9",    # Mint Accent Indicator
    "card_bg": "#FFFFFF",        # Crisp White Card
    "card_border": "#DCE4D9",    # Soft Sage Border
    "primary": "#4A7C63",        # Eucalyptus Green Button
    "primary_hover": "#3B6650",
    "soft_btn": "#EBF2EC",       # Pale Mint Button
    "soft_btn_fg": "#2D4D3D",
    "text_dark": "#223029",      # Charcoal Forest Text
    "text_muted": "#6B7C73",     # Sage Slate Text
    "input_bg": "#FAFCF9",       # Subtle Green-White Input
    "danger": "#C85A48",         # Terracotta Coral (Expired)
    "danger_bg": "#FDF0ED",
    "warning": "#C88A2E",        # Honey Amber (Low Stock)
    "warning_bg": "#FEF6E7",
    "success": "#3D7A5A",        # Fresh Leaf (Healthy)
    "success_bg": "#ECF6F0",
    "table_alt": "#F8FAF6",      # Zebra Row
    "table_sel": "#DCEBE2",      # Selected Row
}

FONT_FAMILY = "Helvetica Neue" if sys.platform == "darwin" else "Segoe UI"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "inventory_data.json")

CATEGORIES = [
    "Meats",
    "Vegetables",
    "Fruits",
    "Seasonings",
]

COLUMNS = [
    ("id", "ID", 48),
    ("name", "Ingredient", 125),
    ("category", "Category", 90),
    ("qty", "Stock Qty", 85),
    ("unit", "Unit", 48),
    ("min_stock", "Min Stock", 72),
    ("purchase_date", "Purchase Date", 96),
    ("shelf_life", "Shelf Life(d)", 80),
    ("expiry_date", "Expiry Date", 96),
    ("supplier", "Supplier", 125),
    ("purchaser", "Purchaser", 85),
    ("status", "Status Alert", 115),
]

SORT_OPTIONS = [
    "Purchase Date (Newest)",
    "Purchase Date (Oldest)",
    "Stock Qty (Low to High)",
    "Stock Qty (High to Low)",
    "Expiry Date (Soonest)",
    "ID (Newest)",
]


def today_str(offset_days=0):
    return (dt.date.today() + dt.timedelta(days=offset_days)).strftime("%Y-%m-%d")


class FreshKitchenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🌿 FreshPantry · Kitchen Ingredient Inventory & Procurement System")
        self.geometry("1380x860")
        self.minsize(1200, 760)
        self.configure(bg=PALETTE["bg_main"])

        self.records = self._load_or_init_data()
        self.next_id = (max(r["id"] for r in self.records) + 1) if self.records else 1
        self.session_records = []
        self.selected_session_id = None
        self.current_page_key = "entry"

        self._setup_styles()
        self._build_layout()
        self._switch_page("entry")

    # ==========================================
    # Persistent Storage & Batch Deduplication
    # ==========================================
    def _default_seed_data(self):
        return [
            {
                "id": 1, "name": "Sliced Beef Chuck", "category": "Meats",
                "qty": 12.5, "unit": "kg", "min_stock": 5.0,
                "purchase_date": today_str(-2), "shelf_life": 14,
                "expiry_date": today_str(12), "supplier": "Prime Ranch Direct",
                "purchaser": "Chef Zhang",
            },
            {
                "id": 2, "name": "Free-Range Chicken", "category": "Meats",
                "qty": 3.0, "unit": "kg", "min_stock": 6.0,
                "purchase_date": today_str(-1), "shelf_life": 5,
                "expiry_date": today_str(4), "supplier": "Green Valley Farm",
                "purchaser": "Alex Li",
            },
            {
                "id": 3, "name": "Organic Baby Bok Choy", "category": "Vegetables",
                "qty": 8.0, "unit": "kg", "min_stock": 4.0,
                "purchase_date": today_str(-5), "shelf_life": 4,
                "expiry_date": today_str(-1), "supplier": "Morning Dew Greens",
                "purchaser": "May Wang",
            },
            {
                "id": 4, "name": "Fresh Green Asparagus", "category": "Vegetables",
                "qty": 4.5, "unit": "kg", "min_stock": 3.0,
                "purchase_date": today_str(-1), "shelf_life": 3,
                "expiry_date": today_str(2), "supplier": "Morning Dew Greens",
                "purchaser": "May Wang",
            },
            {
                "id": 5, "name": "Red Strawberries", "category": "Fruits",
                "qty": 6.0, "unit": "box", "min_stock": 4.0,
                "purchase_date": today_str(0), "shelf_life": 3,
                "expiry_date": today_str(3), "supplier": "Orchard Fresh Co.",
                "purchaser": "May Wang",
            },
            {
                "id": 6, "name": "Fresh Yellow Lemons", "category": "Fruits",
                "qty": 2.0, "unit": "kg", "min_stock": 5.0,
                "purchase_date": today_str(-4), "shelf_life": 10,
                "expiry_date": today_str(6), "supplier": "Orchard Fresh Co.",
                "purchaser": "Alex Li",
            },
            {
                "id": 7, "name": "Premium Soy Sauce", "category": "Seasonings",
                "qty": 2.0, "unit": "jug", "min_stock": 4.0,
                "purchase_date": today_str(-30), "shelf_life": 365,
                "expiry_date": today_str(335), "supplier": "Harbor Pantry Supply",
                "purchaser": "Chef Zhang",
            },
            {
                "id": 8, "name": "Bird's Eye Chili", "category": "Seasonings",
                "qty": 3.5, "unit": "kg", "min_stock": 2.0,
                "purchase_date": today_str(-8), "shelf_life": 7,
                "expiry_date": today_str(-1), "supplier": "Spice Route Trading",
                "purchaser": "Alex Li",
            },
        ]

    @staticmethod
    def _match_key(rec):
        return (
            rec["name"].strip().lower(),
            rec["category"],
            rec["purchase_date"],
            rec["expiry_date"],
            rec.get("unit", "kg").strip().lower(),
        )

    def _deduplicate_records(self, raw_records):
        merged = []
        changed = False
        for rec in raw_records:
            key = self._match_key(rec)
            existing = next((r for r in merged if self._match_key(r) == key), None)
            if existing:
                existing["qty"] = round(float(existing["qty"]) + float(rec["qty"]), 2)
                changed = True
            else:
                merged.append(rec)
        return merged, changed

    def _load_or_init_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # If cached file contains legacy non-English categories, reset cleanly to English seed
                if isinstance(data, list) and data and all(r.get("category") in CATEGORIES for r in data):
                    cleaned, changed = self._deduplicate_records(data)
                    if changed:
                        self._save_data(cleaned)
                    return cleaned
            except Exception:
                pass
        seed = self._default_seed_data()
        self._save_data(seed)
        return seed

    def _save_data(self, records=None):
        data = self.records if records is None else records
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to write local inventory store: {e}")

    def _upsert_into_inventory(self, incoming):
        key = self._match_key(incoming)
        existing = next((r for r in self.records if self._match_key(r) == key), None)
        if existing:
            existing["qty"] = round(float(existing["qty"]) + float(incoming["qty"]), 2)
            existing["min_stock"] = incoming["min_stock"]
            existing["shelf_life"] = incoming["shelf_life"]
            existing["supplier"] = incoming["supplier"]
            existing["purchaser"] = incoming["purchaser"]
            return existing["id"], True
        new_rec = dict(incoming)
        new_rec["id"] = self.next_id
        self.next_id += 1
        self.records.insert(0, new_rec)
        return new_rec["id"], False

    def _upsert_into_session(self, incoming, rec_id):
        key = self._match_key(incoming)
        existing = next((r for r in self.session_records if self._match_key(r) == key), None)
        if existing:
            existing["qty"] = round(float(existing["qty"]) + float(incoming["qty"]), 2)
            existing["min_stock"] = incoming["min_stock"]
            existing["shelf_life"] = incoming["shelf_life"]
            existing["supplier"] = incoming["supplier"]
            existing["purchaser"] = incoming["purchaser"]
        else:
            s_rec = dict(incoming)
            s_rec["id"] = rec_id
            self.session_records.insert(0, s_rec)

    def _reset_to_default(self):
        if not messagebox.askyesno("Reset Sample Data", "Clear accumulated test records and restore the 8 default ingredients?"):
            return
        self.records = self._default_seed_data()
        self.next_id = max(r["id"] for r in self.records) + 1
        self.session_records = []
        self._save_data()
        self._clear_form()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._refresh_inventory_table()

    # ==========================================
    # Styles
    # ==========================================
    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=(FONT_FAMILY, 11), foreground=PALETTE["text_dark"])

        style.configure(
            "Primary.TButton",
            background=PALETTE["primary"],
            foreground="#FFFFFF",
            borderwidth=0,
            padding=(14, 7),
            font=(FONT_FAMILY, 11, "bold"),
        )
        style.map("Primary.TButton", background=[("active", PALETTE["primary_hover"])])

        style.configure(
            "Soft.TButton",
            background=PALETTE["soft_btn"],
            foreground=PALETTE["soft_btn_fg"],
            borderwidth=0,
            padding=(12, 7),
            font=(FONT_FAMILY, 11),
        )
        style.map("Soft.TButton", background=[("active", "#DAE8DD")])

        style.configure(
            "Danger.TButton",
            background=PALETTE["danger_bg"],
            foreground=PALETTE["danger"],
            borderwidth=0,
            padding=(12, 7),
            font=(FONT_FAMILY, 11),
        )
        style.map("Danger.TButton", background=[("active", "#FADBD5")])

        style.configure(
            "Fresh.TCombobox",
            fieldbackground=PALETTE["input_bg"],
            background="#EDF2EC",
            foreground=PALETTE["text_dark"],
            bordercolor=PALETTE["card_border"],
        )

        style.configure("Fresh.TNotebook", background=PALETTE["card_bg"], borderwidth=0)
        style.configure(
            "Fresh.TNotebook.Tab",
            background="#EEF2EC",
            foreground=PALETTE["text_muted"],
            padding=(16, 8),
            borderwidth=0,
            font=(FONT_FAMILY, 11),
        )
        style.map(
            "Fresh.TNotebook.Tab",
            background=[("selected", PALETTE["primary"]), ("active", "#E0E8DE")],
            foreground=[("selected", "#FFFFFF"), ("active", PALETTE["text_dark"])],
        )

        style.configure(
            "Fresh.Treeview",
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground=PALETTE["text_dark"],
            rowheight=32,
            borderwidth=0,
            font=(FONT_FAMILY, 10),
        )
        style.configure(
            "Fresh.Treeview.Heading",
            background="#EDF2EC",
            foreground=PALETTE["text_dark"],
            relief="flat",
            padding=(6, 7),
            font=(FONT_FAMILY, 10, "bold"),
        )
        style.map(
            "Fresh.Treeview",
            background=[("selected", PALETTE["table_sel"])],
            foreground=[("selected", PALETTE["text_dark"])],
        )

    # ==========================================
    # Layout & Sidebar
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
        tk.Label(
            brand, text="🌿 FreshPantry",
            bg=PALETTE["bg_sidebar"], fg="#FFFFFF",
            font=(FONT_FAMILY, 18, "bold"), anchor="w"
        ).pack(fill="x")
        tk.Label(
            brand, text="Kitchen Freshness & Procurement",
            bg=PALETTE["bg_sidebar"], fg=PALETTE["accent_mint"],
            font=(FONT_FAMILY, 10), anchor="w"
        ).pack(fill="x", pady=(3, 0))

        tk.Frame(self.sidebar, bg="#395246", height=1).pack(fill="x", padx=18, pady=(0, 14))

        self.nav_widgets = {}

        def add_section_title(text):
            tk.Label(
                self.sidebar, text=text,
                bg=PALETTE["bg_sidebar"], fg="#8FA99B",
                font=(FONT_FAMILY, 9, "bold"), anchor="w"
            ).pack(fill="x", padx=20, pady=(10, 5))

        def add_nav_item(key, icon, title, has_badge=False):
            row = tk.Frame(self.sidebar, bg=PALETTE["bg_sidebar"], cursor="hand2")
            row.pack(fill="x", padx=12, pady=2)

            bar = tk.Frame(row, bg=PALETTE["bg_sidebar"], width=4)
            bar.pack(side="left", fill="y", pady=4)

            lbl = tk.Label(
                row, text=f"  {icon}  {title}",
                bg=PALETTE["bg_sidebar"], fg="#DCE7E0",
                font=(FONT_FAMILY, 11), anchor="w", pady=9
            )
            lbl.pack(side="left", fill="x", expand=True)

            badge = None
            if has_badge:
                badge = tk.Label(
                    row, text="0",
                    bg="#3C584B", fg="#FFFFFF",
                    font=(FONT_FAMILY, 9, "bold"), padx=7, pady=1
                )
                badge.pack(side="right", padx=(0, 10))

            self.nav_widgets[key] = {"row": row, "bar": bar, "lbl": lbl, "badge": badge}

            def on_click(_e, k=key):
                self._switch_page(k)

            def on_enter(_e, k=key):
                if self.current_page_key != k:
                    self._set_nav_bg(k, PALETTE["bg_side_hover"])

            def on_leave(_e, k=key):
                if self.current_page_key != k:
                    self._set_nav_bg(k, PALETTE["bg_sidebar"])

            targets = [row, bar, lbl] + ([badge] if badge else [])
            for w in targets:
                w.bind("<Button-1>", on_click)
                w.bind("<Enter>", on_enter)
                w.bind("<Leave>", on_leave)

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
        tk.Label(
            bottom, text="● Auto-Synced & Persistent",
            bg="#21332B", fg=PALETTE["accent_mint"],
            font=(FONT_FAMILY, 9, "bold"), anchor="w"
        ).pack(fill="x")
        tk.Label(
            bottom, text="Different dates create new batches;\nall entries sync to category & alert tables.",
            bg="#21332B", fg="#AFC2B7",
            font=(FONT_FAMILY, 9), justify="left", anchor="w"
        ).pack(fill="x", pady=(3, 8))

        reset_lbl = tk.Label(
            bottom, text="🔄 Reset Sample Data",
            bg="#31493E", fg="#DCE7E0",
            font=(FONT_FAMILY, 9), pady=5, cursor="hand2"
        )
        reset_lbl.pack(fill="x")
        reset_lbl.bind("<Button-1>", lambda _e: self._reset_to_default())

    def _set_nav_bg(self, key, bg_color, active=False):
        item = self.nav_widgets[key]
        item["row"].configure(bg=bg_color)
        item["lbl"].configure(
            bg=bg_color,
            fg="#FFFFFF" if active else "#DCE7E0",
            font=(FONT_FAMILY, 11, "bold") if active else (FONT_FAMILY, 11),
        )
        item["bar"].configure(bg=PALETTE["accent_mint"] if active else bg_color)

    def _switch_page(self, key):
        self.current_page_key = key
        for k in self.nav_widgets:
            if k == key:
                self._set_nav_bg(k, PALETTE["bg_side_active"], active=True)
            else:
                self._set_nav_bg(k, PALETTE["bg_sidebar"], active=False)

        self.entry_page.pack_forget()
        self.inventory_page.pack_forget()

        if key == "entry":
            self.header_title_var.set("Wholesale Ingredient Entry")
            self.header_sub_var.set("Single entry point: syncs to category tables & alert lists; bottom shows current batch only")
            self.entry_page.pack(fill="both", expand=True)
            self._refresh_wholesale_tabs()
        else:
            meta = {
                "Meats": ("🥩 Meats Stock Inventory", "All meat batches currently in stock (separated by date), with sorting & usage tracking"),
                "Vegetables": ("🥬 Vegetables Stock Inventory", "All vegetable batches currently in stock (separated by date), with sorting & usage tracking"),
                "Fruits": ("🍓 Fruits Stock Inventory", "All fruit batches currently in stock (separated by date), with sorting & usage tracking"),
                "Seasonings": ("🧂 Seasonings Stock Inventory", "All seasoning batches currently in stock (separated by date), with sorting & usage tracking"),
                "expired": ("⏰ Expired & Expiring Soon", "All batches already expired or expiring within 2 days"),
                "low_stock": ("📉 Low Stock Alert List", "All batches at or below minimum stock threshold requiring restock"),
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
    # Top Header & Dynamic KPI Pills
    # ==========================================
    def _build_top_header(self):
        header = tk.Frame(self.main_area, bg=PALETTE["bg_main"])
        header.pack(fill="x", pady=(0, 12))

        left = tk.Frame(header, bg=PALETTE["bg_main"])
        left.pack(side="left")
        self.header_title_var = tk.StringVar()
        self.header_sub_var = tk.StringVar()
        tk.Label(
            left, textvariable=self.header_title_var,
            bg=PALETTE["bg_main"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 18, "bold")
        ).pack(anchor="w")
        tk.Label(
            left, textvariable=self.header_sub_var,
            bg=PALETTE["bg_main"], fg=PALETTE["text_muted"],
            font=(FONT_FAMILY, 10)
        ).pack(anchor="w", pady=(2, 0))

        kpi_box = tk.Frame(header, bg=PALETTE["bg_main"])
        kpi_box.pack(side="right")

        self.kpi_title1_var = tk.StringVar(value="Total Stock Batches")
        self.kpi_title2_var = tk.StringVar(value="Expired / Expiring")
        self.kpi_title3_var = tk.StringVar(value="Low Stock")

        self.kpi_total_var = tk.StringVar(value="0")
        self.kpi_exp_var = tk.StringVar(value="0")
        self.kpi_low_var = tk.StringVar(value="0")

        self._make_kpi_pill(kpi_box, self.kpi_title1_var, self.kpi_total_var, PALETTE["success_bg"], PALETTE["success"])
        self._make_kpi_pill(kpi_box, self.kpi_title2_var, self.kpi_exp_var, PALETTE["danger_bg"], PALETTE["danger"])
        self._make_kpi_pill(kpi_box, self.kpi_title3_var, self.kpi_low_var, PALETTE["warning_bg"], PALETTE["warning"])

    def _make_kpi_pill(self, parent, title_var, value_var, bg, fg):
        pill = tk.Frame(parent, bg=bg, padx=14, pady=6, highlightbackground=PALETTE["card_border"], highlightthickness=1)
        pill.pack(side="left", padx=(8, 0))
        tk.Label(pill, textvariable=title_var, bg=bg, fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)).pack()
        tk.Label(pill, textvariable=value_var, bg=bg, fg=fg, font=(FONT_FAMILY, 14, "bold")).pack()

    def _make_card(self, parent):
        return tk.Frame(
            parent, bg=PALETTE["card_bg"],
            highlightbackground=PALETTE["card_border"], highlightthickness=1,
            padx=18, pady=14
        )

    # ==========================================
    # Page 1: Wholesale Entry
    # ==========================================
    def _build_entry_page(self):
        entry_card = self._make_card(self.entry_page)
        entry_card.pack(fill="x", pady=(0, 14))

        top_bar = tk.Frame(entry_card, bg=PALETTE["card_bg"])
        top_bar.pack(fill="x", pady=(0, 10))

        tk.Label(
            top_bar, text="🌱 Ingredient Entry System",
            bg=PALETTE["card_bg"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 13, "bold")
        ).pack(side="left")

        mode_frame = tk.Frame(top_bar, bg=PALETTE["card_bg"])
        mode_frame.pack(side="right")

        self.btn_mode_single = ttk.Button(
            mode_frame, text="✏️ Single Entry", style="Primary.TButton",
            command=lambda: self._switch_entry_mode("single")
        )
        self.btn_mode_single.pack(side="left", padx=(0, 6))

        self.btn_mode_batch = ttk.Button(
            mode_frame, text="📊 Excel / CSV Batch Import", style="Soft.TButton",
            command=lambda: self._switch_entry_mode("batch")
        )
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

        tk.Label(
            b_bar, text="🧾 Current Wholesale Batch (Status reflects real-time total stock)",
            bg=PALETTE["card_bg"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 13, "bold")
        ).pack(side="left")

        self.session_count_var = tk.StringVar(value="0 batches entered this session")
        tk.Label(
            b_bar, textvariable=self.session_count_var,
            bg=PALETTE["card_bg"], fg=PALETTE["primary"],
            font=(FONT_FAMILY, 10, "bold")
        ).pack(side="right")

        self.wholesale_body = tk.Frame(bottom_card, bg=PALETTE["card_bg"])
        self.wholesale_body.pack(fill="both", expand=True)

        self.wholesale_empty_frame = tk.Frame(
            self.wholesale_body, bg="#F8FAF6",
            highlightbackground=PALETTE["card_border"], highlightthickness=1
        )
        tk.Label(
            self.wholesale_empty_frame,
            text="🌿 No ingredients entered in this wholesale session yet\n\nUse Single Entry or Excel / CSV Batch Import above.\nEntered items appear here by category (Meats / Vegetables / Fruits / Seasonings) and sync to all inventory & alert tables.",
            bg="#F8FAF6", fg=PALETTE["text_muted"],
            font=(FONT_FAMILY, 11), justify="center"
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
        self.var_purchaser = tk.StringVar()

        self.var_purchase_date.trace_add("write", self._auto_calc_expiry)
        self.var_shelf_life.trace_add("write", self._auto_calc_expiry)

        grid = tk.Frame(self.single_panel, bg=PALETTE["card_bg"])
        grid.pack(fill="x")
        for c in range(5):
            grid.columnconfigure(c, weight=1)

        def add_field(row, col, label_text, widget_fn):
            cell = tk.Frame(grid, bg=PALETTE["card_bg"])
            cell.grid(row=row, column=col, sticky="ew", padx=6, pady=4)
            tk.Label(
                cell, text=label_text, bg=PALETTE["card_bg"],
                fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9, "bold"), anchor="w"
            ).pack(fill="x")
            w = widget_fn(cell)
            w.pack(fill="x", pady=(2, 0))

        def make_entry(parent, var):
            return tk.Entry(
                parent, textvariable=var, bg=PALETTE["input_bg"], fg=PALETTE["text_dark"],
                relief="solid", bd=1, highlightthickness=0, font=(FONT_FAMILY, 10)
            )

        add_field(0, 0, "Ingredient Name *", lambda p: make_entry(p, self.var_name))
        add_field(0, 1, "Category *", lambda p: ttk.Combobox(p, textvariable=self.var_category, values=CATEGORIES, state="readonly", style="Fresh.TCombobox"))
        add_field(0, 2, "Quantity *", lambda p: make_entry(p, self.var_qty))
        add_field(0, 3, "Unit", lambda p: ttk.Combobox(p, textvariable=self.var_unit, values=["kg", "g", "pcs", "box", "bag", "jug", "bottle"], style="Fresh.TCombobox"))
        add_field(0, 4, "Min Stock Alert *", lambda p: make_entry(p, self.var_min_stock))

        add_field(1, 0, "Purchase Date (YYYY-MM-DD)", lambda p: make_entry(p, self.var_purchase_date))
        add_field(1, 1, "Shelf Life (Days)", lambda p: make_entry(p, self.var_shelf_life))
        add_field(1, 2, "Expiry Date (Auto / Editable)", lambda p: make_entry(p, self.var_expiry_date))
        add_field(1, 3, "Supplier *", lambda p: make_entry(p, self.var_supplier))
        add_field(1, 4, "Purchaser *", lambda p: make_entry(p, self.var_purchaser))

        btn_row = tk.Frame(self.single_panel, bg=PALETTE["card_bg"])
        btn_row.pack(fill="x", pady=(10, 0), padx=6)

        self.edit_hint_var = tk.StringVar(value="Enter details & click Add to Stock: different dates create separate batches and sync to all tables")
        tk.Label(
            btn_row, textvariable=self.edit_hint_var,
            bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)
        ).pack(side="left")

        ttk.Button(btn_row, text="🧹 Clear", style="Soft.TButton", command=self._clear_form).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="🗑️ Remove Selected", style="Danger.TButton", command=self._delete_session_selected).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="🔄 Update Selected", style="Soft.TButton", command=self._update_session_selected).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="✨ Add to Stock", style="Primary.TButton", command=self._add_record).pack(side="right")

    def _build_batch_entry_panel(self):
        self.batch_panel = tk.Frame(
            self.entry_container, bg="#F8FAF6", padx=18, pady=16,
            highlightbackground=PALETTE["card_border"], highlightthickness=1
        )

        tk.Label(
            self.batch_panel,
            text="Batch Import Procurement Sheet (auto-routes to Meats / Vegetables / Fruits / Seasonings & Alert Lists)",
            bg="#F8FAF6", fg=PALETTE["text_dark"], font=(FONT_FAMILY, 11, "bold")
        ).pack(anchor="w")

        excel_tip = "Supports .xlsx (Excel) & .csv" if HAS_OPENPYXL else "Supports .csv (install openpyxl for .xlsx)"
        tk.Label(
            self.batch_panel,
            text=f"Columns: Ingredient Name, Category, Quantity, Unit, Min Stock, Purchase Date, Shelf Life (Days), Expiry Date, Supplier, Purchaser  |  {excel_tip}",
            bg="#F8FAF6", fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)
        ).pack(anchor="w", pady=(4, 12))

        btns = tk.Frame(self.batch_panel, bg="#F8FAF6")
        btns.pack(fill="x")
        ttk.Button(btns, text="📥 Download CSV Template", style="Soft.TButton", command=self._export_template).pack(side="left", padx=(0, 10))
        ttk.Button(btns, text="📂 Select Excel / CSV File", style="Primary.TButton", command=self._import_file).pack(side="left")

        self.batch_status_var = tk.StringVar(value="No batch file imported yet")
        tk.Label(
            btns, textvariable=self.batch_status_var,
            bg="#F8FAF6", fg=PALETTE["primary"], font=(FONT_FAMILY, 10)
        ).pack(side="left", padx=14)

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
        tk.Label(
            toolbar, textvariable=self.inv_card_title_var,
            bg=PALETTE["card_bg"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 13, "bold")
        ).pack(side="left")

        controls = tk.Frame(toolbar, bg=PALETTE["card_bg"])
        controls.pack(side="right")

        tk.Label(controls, text="Sort:", bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 10)).pack(side="left")
        self.sort_var = tk.StringVar(value=SORT_OPTIONS[0])
        sort_cb = ttk.Combobox(
            controls, textvariable=self.sort_var, values=SORT_OPTIONS,
            state="readonly", width=21, style="Fresh.TCombobox"
        )
        sort_cb.pack(side="left", padx=(4, 12))
        sort_cb.bind("<<ComboboxSelected>>", lambda _e: self._refresh_inventory_table())

        tk.Label(controls, text="🔍 Search:", bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 10)).pack(side="left")
        self.inv_search_var = tk.StringVar()
        self.inv_search_var.trace_add("write", lambda *_: self._refresh_inventory_table())
        tk.Entry(
            controls, textvariable=self.inv_search_var, width=18,
            bg=PALETTE["input_bg"], fg=PALETTE["text_dark"], relief="solid", bd=1, font=(FONT_FAMILY, 10)
        ).pack(side="left", padx=(4, 12))

        ttk.Button(controls, text="➖ Use / Deduct", style="Soft.TButton", command=self._consume_inventory_selected).pack(side="left", padx=(0, 6))
        ttk.Button(controls, text="🗑️ Delete", style="Danger.TButton", command=self._delete_inventory_selected).pack(side="left")

        self.inv_tree = self._create_treeview(card, on_select=None)

    def _create_treeview(self, parent, on_select=None):
        container = tk.Frame(parent, bg="#FFFFFF")
        container.pack(fill="both", expand=True)

        col_ids = [c[0] for c in COLUMNS]
        tree = ttk.Treeview(container, columns=col_ids, show="headings", style="Fresh.Treeview")

        for col_id, col_title, col_w in COLUMNS:
            tree.heading(col_id, text=col_title)
            anchor = "center" if col_id in ("id", "qty", "unit", "min_stock", "purchase_date", "shelf_life", "expiry_date", "status") else "w"
            tree.column(col_id, width=col_w, anchor=anchor, minwidth=45)

        tree.tag_configure("expired", background=PALETTE["danger_bg"], foreground=PALETTE["danger"])
        tree.tag_configure("expiring", background="#FFF8EC", foreground="#A66A14")
        tree.tag_configure("low", background=PALETTE["warning_bg"], foreground=PALETTE["warning"])
        tree.tag_configure("even", background=PALETTE["table_alt"])
        tree.tag_configure("odd", background="#FFFFFF")

        y_scroll = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        if on_select:
            tree.bind("<<TreeviewSelect>>", on_select)
        return tree

    # ==========================================
    # Status Calculation, KPI Updates & Refresh
    # ==========================================
    def _auto_calc_expiry(self, *_):
        try:
            p_date = dt.datetime.strptime(self.var_purchase_date.get().strip(), "%Y-%m-%d").date()
            days = int(self.var_shelf_life.get().strip())
            self.var_expiry_date.set((p_date + dt.timedelta(days=days)).strftime("%Y-%m-%d"))
        except ValueError:
            pass

    def _compute_flags(self, rec):
        today = dt.date.today()
        is_expired_or_soon = False
        is_expired = False
        is_low = float(rec["qty"]) <= float(rec["min_stock"])

        try:
            exp = dt.datetime.strptime(rec["expiry_date"], "%Y-%m-%d").date()
            days_left = (exp - today).days
            if days_left < 0:
                is_expired = True
                is_expired_or_soon = True
                exp_label = f"🔴 Expired {-days_left}d"
            elif days_left == 0:
                is_expired_or_soon = True
                exp_label = "🟠 Exp Today"
            elif days_left <= 2:
                is_expired_or_soon = True
                exp_label = f"🟠 Exp in {days_left}d"
            else:
                exp_label = ""
        except ValueError:
            exp_label = ""

        if is_expired:
            status, tag = exp_label, "expired"
        elif is_expired_or_soon and is_low:
            status, tag = f"{exp_label} & Low", "expiring"
        elif is_expired_or_soon:
            status, tag = exp_label, "expiring"
        elif is_low:
            status, tag = "🟡 Low Stock", "low"
        else:
            status, tag = "🟢 Fresh & OK", "normal"

        return is_expired_or_soon, is_low, status, tag

    def _refresh_kpi_and_badges(self):
        all_exp, all_low = 0, 0
        for r in self.records:
            is_exp, is_low, _, _ = self._compute_flags(r)
            if is_exp:
                all_exp += 1
            if is_low:
                all_low += 1
        self.nav_widgets["expired"]["badge"].configure(text=str(all_exp))
        self.nav_widgets["low_stock"]["badge"].configure(text=str(all_low))

        key = self.current_page_key
        if key == "entry":
            t1, t2, t3 = "Total Stock Batches", "Expired / Expiring", "Low Stock"
            scope = self.records
        elif key in CATEGORIES:
            t1, t2, t3 = f"{key} Batches", f"{key} Exp / Soon", f"{key} Low Stock"
            scope = [r for r in self.records if r["category"] == key]
        elif key == "expired":
            t1, t2, t3 = "Exp / Soon Batches", "Expired / Expiring", "Also Low Stock"
            scope = [r for r in self.records if self._compute_flags(r)[0]]
        else:
            t1, t2, t3 = "Low Stock Batches", "Also Exp / Soon", "Low Stock"
            scope = [r for r in self.records if self._compute_flags(r)[1]]

        scope_exp, scope_low = 0, 0
        for r in scope:
            is_exp, is_low, _, _ = self._compute_flags(r)
            if is_exp:
                scope_exp += 1
            if is_low:
                scope_low += 1

        self.kpi_title1_var.set(t1)
        self.kpi_title2_var.set(t2)
        self.kpi_title3_var.set(t3)
        self.kpi_total_var.set(str(len(scope)))
        self.kpi_exp_var.set(str(scope_exp))
        self.kpi_low_var.set(str(scope_low))

    def _refresh_wholesale_tabs(self):
        n = len(self.session_records)
        self.session_count_var.set(f"{n} batch{'es' if n != 1 else ''} entered this session")
        for tab_id in self.wholesale_notebook.tabs():
            self.wholesale_notebook.forget(tab_id)

        tab_icons = {
            "Meats": "🥩 Meats",
            "Vegetables": "🥬 Vegetables",
            "Fruits": "🍓 Fruits",
            "Seasonings": "🧂 Seasonings",
        }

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
            self.wholesale_notebook.add(tab_frame, text=f"  {tab_icons[cat]} ({len(cat_rows)})  ")
            tree = self._create_treeview(tab_frame, on_select=self._on_session_tree_select)
            for idx, r in enumerate(cat_rows):
                inv_rec = next((x for x in self.records if x["id"] == r["id"]), r)
                _, _, status, tag = self._compute_flags(inv_rec)
                qty_display = (
                    f"{r['qty']} (Tot {inv_rec['qty']})"
                    if float(inv_rec["qty"]) != float(r["qty"])
                    else str(r["qty"])
                )
                row_tag = tag if tag != "normal" else ("even" if idx % 2 == 0 else "odd")
                tree.insert("", "end", values=(
                    r["id"], r["name"], r["category"], qty_display, r["unit"],
                    inv_rec["min_stock"], inv_rec["purchase_date"], inv_rec["shelf_life"],
                    inv_rec["expiry_date"], inv_rec["supplier"], inv_rec["purchaser"], status
                ), tags=(row_tag,))

    def _refresh_inventory_table(self):
        if self.current_page_key == "entry":
            return

        for item in self.inv_tree.get_children():
            self.inv_tree.delete(item)

        kw = self.inv_search_var.get().strip().lower()
        filtered = []
        for r in self.records:
            is_exp, is_low, status, tag = self._compute_flags(r)
            key = self.current_page_key
            if key in CATEGORIES and r["category"] != key:
                continue
            if key == "expired" and not is_exp:
                continue
            if key == "low_stock" and not is_low:
                continue
            if kw:
                haystack = " ".join(str(r[k]) for k in ("name", "category", "supplier", "purchaser")).lower()
                if kw not in haystack:
                    continue
            filtered.append((r, status, tag))

        sort_choice = self.sort_var.get()
        if sort_choice == "Purchase Date (Newest)":
            filtered.sort(key=lambda x: (x[0]["purchase_date"], x[0]["id"]), reverse=True)
        elif sort_choice == "Purchase Date (Oldest)":
            filtered.sort(key=lambda x: (x[0]["purchase_date"], x[0]["id"]), reverse=False)
        elif sort_choice == "Stock Qty (Low to High)":
            filtered.sort(key=lambda x: float(x[0]["qty"]), reverse=False)
        elif sort_choice == "Stock Qty (High to Low)":
            filtered.sort(key=lambda x: float(x[0]["qty"]), reverse=True)
        elif sort_choice == "Expiry Date (Soonest)":
            filtered.sort(key=lambda x: x[0]["expiry_date"], reverse=False)
        else:
            filtered.sort(key=lambda x: x[0]["id"], reverse=True)

        for idx, (r, status, tag) in enumerate(filtered):
            row_tag = tag if tag != "normal" else ("even" if idx % 2 == 0 else "odd")
            self.inv_tree.insert("", "end", values=(
                r["id"], r["name"], r["category"], r["qty"], r["unit"],
                r["min_stock"], r["purchase_date"], r["shelf_life"],
                r["expiry_date"], r["supplier"], r["purchaser"], status
            ), tags=(row_tag,))

    # ==========================================
    # CRUD & Stock Usage Actions
    # ==========================================
    def _collect_form_data(self):
        name = self.var_name.get().strip()
        supplier = self.var_supplier.get().strip()
        purchaser = self.var_purchaser.get().strip()
        if not name or not supplier or not purchaser:
            messagebox.showwarning("Missing Fields", "Please fill in Ingredient Name, Supplier, and Purchaser.")
            return None
        try:
            qty = float(self.var_qty.get().strip())
            min_stock = float(self.var_min_stock.get().strip())
            shelf_life = int(self.var_shelf_life.get().strip())
            if qty <= 0 or min_stock < 0:
                raise ValueError
            dt.datetime.strptime(self.var_purchase_date.get().strip(), "%Y-%m-%d")
            dt.datetime.strptime(self.var_expiry_date.get().strip(), "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Invalid Format", "Ensure Quantity (>0), Min Stock, and Shelf Life are numbers, and dates follow YYYY-MM-DD.")
            return None

        return {
            "name": name,
            "category": self.var_category.get(),
            "qty": round(qty, 2),
            "unit": self.var_unit.get().strip() or "kg",
            "min_stock": round(min_stock, 2),
            "purchase_date": self.var_purchase_date.get().strip(),
            "shelf_life": shelf_life,
            "expiry_date": self.var_expiry_date.get().strip(),
            "supplier": supplier,
            "purchaser": purchaser,
        }

    def _add_record(self):
        data = self._collect_form_data()
        if not data:
            return
        rec_id, merged = self._upsert_into_inventory(data)
        self._upsert_into_session(data, rec_id)
        self._save_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._refresh_inventory_table()

        inv_rec = next((x for x in self.records if x["id"] == rec_id), data)
        is_exp, is_low, _, _ = self._compute_flags(inv_rec)
        synced = [f"[{data['category']} Inventory]"]
        if is_exp:
            synced.append("[Expired / Expiring]")
        if is_low:
            synced.append("[Low Stock Alerts]")
        sync_msg = ", ".join(synced)

        self._clear_form()
        if merged:
            self.edit_hint_var.set(f"✅ Merged into batch #{rec_id} {data['name']} (Total: {inv_rec['qty']}); synced to {sync_msg}")
        else:
            self.edit_hint_var.set(f"✅ Added batch #{rec_id} {data['name']}; synced to {sync_msg}")

    def _on_session_tree_select(self, event):
        sel = event.widget.selection()
        if not sel:
            return
        vals = event.widget.item(sel[0], "values")
        if not vals:
            return
        rec_id = int(vals[0])
        rec = next((r for r in self.session_records if r["id"] == rec_id), None)
        if not rec:
            return
        self.selected_session_id = rec_id
        self.var_name.set(rec["name"])
        self.var_category.set(rec["category"])
        self.var_qty.set(str(rec["qty"]))
        self.var_unit.set(rec["unit"])
        self.var_min_stock.set(str(rec["min_stock"]))
        self.var_purchase_date.set(rec["purchase_date"])
        self.var_shelf_life.set(str(rec["shelf_life"]))
        self.var_expiry_date.set(rec["expiry_date"])
        self.var_supplier.set(rec["supplier"])
        self.var_purchaser.set(rec["purchaser"])
        self.edit_hint_var.set(f"Editing session entry #{rec_id}: {rec['name']}")
        self._switch_entry_mode("single")

    def _update_session_selected(self):
        if self.selected_session_id is None:
            messagebox.showinfo("No Selection", "Please click a row in the table below before updating.")
            return
        data = self._collect_form_data()
        if not data:
            return
        s_rec = next((r for r in self.session_records if r["id"] == self.selected_session_id), None)
        inv_rec = next((r for r in self.records if r["id"] == self.selected_session_id), None)
        if s_rec and inv_rec:
            if self._match_key(s_rec) == self._match_key(data):
                qty_diff = round(data["qty"] - float(s_rec["qty"]), 2)
                inv_rec["qty"] = round(max(0.0, float(inv_rec["qty"]) + qty_diff), 2)
                for k in ("min_stock", "shelf_life", "supplier", "purchaser"):
                    inv_rec[k] = data[k]
                s_rec.update(data)
            else:
                inv_rec["qty"] = round(float(inv_rec["qty"]) - float(s_rec["qty"]), 2)
                if inv_rec["qty"] <= 0:
                    self.records = [r for r in self.records if r["id"] != self.selected_session_id]
                self.session_records = [r for r in self.session_records if r["id"] != self.selected_session_id]
                new_id, _ = self._upsert_into_inventory(data)
                self._upsert_into_session(data, new_id)
        self._save_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._refresh_inventory_table()
        self._clear_form()

    def _delete_session_selected(self):
        if self.selected_session_id is None:
            messagebox.showinfo("No Selection", "Please click a row in the table below before removing.")
            return
        s_rec = next((r for r in self.session_records if r["id"] == self.selected_session_id), None)
        inv_rec = next((r for r in self.records if r["id"] == self.selected_session_id), None)
        if s_rec and inv_rec:
            inv_rec["qty"] = round(float(inv_rec["qty"]) - float(s_rec["qty"]), 2)
            if inv_rec["qty"] <= 0:
                self.records = [r for r in self.records if r["id"] != self.selected_session_id]
        self.session_records = [r for r in self.session_records if r["id"] != self.selected_session_id]
        self._save_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._refresh_inventory_table()
        self._clear_form()

    def _clear_form(self):
        self.selected_session_id = None
        self.var_name.set("")
        self.var_qty.set("10")
        self.var_min_stock.set("5")
        self.var_purchase_date.set(today_str(0))
        self.var_shelf_life.set("7")
        self.var_supplier.set("")
        self.var_purchaser.set("")
        self.edit_hint_var.set("Enter details & click Add to Stock: different dates create separate batches and sync to all tables")

    def _consume_inventory_selected(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select an ingredient row to deduct stock from.")
            return
        rec_id = int(self.inv_tree.item(sel[0], "values")[0])
        rec = next((r for r in self.records if r["id"] == rec_id), None)
        if not rec:
            return
        amount = simpledialog.askfloat(
            "Use / Deduct Stock",
            f"Ingredient: {rec['name']} (Purchased {rec['purchase_date']}, Current: {rec['qty']} {rec['unit']})\nEnter quantity used:",
            minvalue=0.01,
            maxvalue=max(0.01, float(rec["qty"])),
            parent=self,
        )
        if amount is None:
            return
        rec["qty"] = round(max(0.0, float(rec["qty"]) - amount), 2)
        self._save_data()
        self._refresh_kpi_and_badges()
        self._refresh_inventory_table()

    def _delete_inventory_selected(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showinfo("No Selection", "Please select a record to delete.")
            return
        rec_id = int(self.inv_tree.item(sel[0], "values")[0])
        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete batch #{rec_id} from inventory?"):
            return
        self.records = [r for r in self.records if r["id"] != rec_id]
        self.session_records = [r for r in self.session_records if r["id"] != rec_id]
        self._save_data()
        self._refresh_kpi_and_badges()
        self._refresh_inventory_table()

    # ==========================================
    # Excel / CSV Batch Import & Export
    # ==========================================
    def _export_template(self):
        path = filedialog.asksaveasfilename(
            title="Save Batch Import Template",
            defaultextension=".csv",
            initialfile="ingredient_import_template.csv",
            filetypes=[("CSV Files", "*.csv")],
        )
        if not path:
            return
        headers = ["Ingredient Name", "Category", "Quantity", "Unit", "Min Stock", "Purchase Date", "Shelf Life (Days)", "Expiry Date", "Supplier", "Purchaser"]
        sample_rows = [
            ["Free-Range Chicken", "Meats", "2", "pcs", "4", today_str(-1), "5", today_str(4), "Green Valley Farm", "Chef Zhang"],
            ["Free-Range Chicken", "Meats", "3", "pcs", "4", today_str(0), "5", today_str(5), "Green Valley Farm", "Chef Zhang"],
            ["Organic Tomatoes", "Vegetables", "2", "kg", "5", today_str(-2), "5", today_str(3), "Morning Dew Greens", "May Wang"],
            ["Shine Muscat Grapes", "Fruits", "8", "kg", "3", today_str(0), "5", today_str(5), "Orchard Fresh Co.", "May Wang"],
            ["Sichuan Peppercorns", "Seasonings", "3", "bag", "2", today_str(-40), "30", today_str(-10), "Spice Route Trading", "Alex Li"],
        ]
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(sample_rows)
        messagebox.showinfo("Template Saved", f"CSV template saved to:\n{path}")

    def _normalize_category(self, raw):
        s = str(raw).strip().lower()
        if "meat" in s or "肉" in s:
            return "Meats"
        if "veg" in s or "菜" in s:
            return "Vegetables"
        if "fruit" in s or "果" in s:
            return "Fruits"
        return "Seasonings"

    def _import_file(self):
        filetypes = [("Excel / CSV Files", "*.xlsx *.csv")] if HAS_OPENPYXL else [("CSV Files", "*.csv")]
        path = filedialog.askopenfilename(title="Select Batch Import File", filetypes=filetypes)
        if not path:
            return

        ext = os.path.splitext(path)[1].lower()
        rows = []
        try:
            if ext == ".csv":
                with open(path, "r", encoding="utf-8-sig") as f:
                    all_rows = list(csv.reader(f))
                    rows = all_rows[1:] if len(all_rows) > 1 else []
            elif ext == ".xlsx" and HAS_OPENPYXL:
                wb = openpyxl.load_workbook(path, data_only=True)
                all_rows = list(wb.active.iter_rows(values_only=True))
                rows = all_rows[1:] if len(all_rows) > 1 else []
            else:
                messagebox.showwarning("Unsupported File", "Please use .csv or install openpyxl for .xlsx files.")
                return
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to read file: {e}")
            return

        total_rows, merged_count, new_count = 0, 0, 0
        for row in rows:
            if not row or not row[0]:
                continue
            try:
                p_date = str(row[5]).strip()[:10] if len(row) > 5 and row[5] else today_str(0)
                shelf_life = int(row[6]) if len(row) > 6 and row[6] not in (None, "") else 7
                exp_date = str(row[7]).strip()[:10] if len(row) > 7 and row[7] else today_str(shelf_life)

                rec = {
                    "name": str(row[0]).strip(),
                    "category": self._normalize_category(row[1] if len(row) > 1 else ""),
                    "qty": round(float(row[2]), 2) if len(row) > 2 and row[2] not in (None, "") else 0.0,
                    "unit": str(row[3]).strip() if len(row) > 3 and row[3] else "kg",
                    "min_stock": round(float(row[4]), 2) if len(row) > 4 and row[4] not in (None, "") else 5.0,
                    "purchase_date": p_date,
                    "shelf_life": shelf_life,
                    "expiry_date": exp_date,
                    "supplier": str(row[8]).strip() if len(row) > 8 and row[8] else "Default Supplier",
                    "purchaser": str(row[9]).strip() if len(row) > 9 and row[9] else "Kitchen Staff",
                }
                rec_id, was_merged = self._upsert_into_inventory(rec)
                self._upsert_into_session(rec, rec_id)
                total_rows += 1
                if was_merged:
                    merged_count += 1
                else:
                    new_count += 1
            except Exception:
                continue

        self._save_data()
        self._refresh_kpi_and_badges()
        self._refresh_wholesale_tabs()
        self._refresh_inventory_table()
        msg = f"✅ Imported {total_rows} rows ({new_count} new batches, {merged_count} merged); synced to all tables!"
        self.batch_status_var.set(msg)
        messagebox.showinfo("Import Complete", msg)


if __name__ == "__main__":
    app = FreshKitchenApp()
    app.mainloop()