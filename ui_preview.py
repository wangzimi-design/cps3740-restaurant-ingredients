import csv
import datetime as dt
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# 尝试导入 openpyxl 以支持直接读取 .xlsx，如果没有安装也可用内置 csv
try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


# ==========================================
# 清新自然·鼠尾草森系配色方案 (Botanical Sage & Cream)
# ==========================================
PALETTE = {
    "bg_main": "#F4F6F0",        # 温润燕麦米白（主背景）
    "bg_sidebar": "#2B4036",     # 深森鼠尾草绿（侧边栏）
    "bg_side_hover": "#395547",  # 侧边栏悬停/选中
    "accent_mint": "#8FC1A9",    # 薄荷嫩绿点缀
    "card_bg": "#FFFFFF",        # 纯白卡片
    "card_border": "#DDE5DA",    # 柔和灰绿描边
    "primary": "#4A7C63",        # 尤加利绿主按钮
    "primary_hover": "#3B6650",
    "soft_btn": "#EBF2EC",       # 浅薄荷辅助按钮
    "soft_btn_fg": "#2D4D3D",
    "text_dark": "#223029",      # 深炭绿文字
    "text_muted": "#6B7C73",     # 灰绿辅助文字
    "input_bg": "#FAFCF9",       # 输入框微绿白
    "danger": "#C85A48",         # 柔陶土红（过期）
    "danger_bg": "#FDF0ED",
    "warning": "#C88A2E",        # 暖蜂蜜琥珀（告急）
    "warning_bg": "#FEF6E7",
    "success": "#3D7A5A",        # 嫩叶绿（新鲜充足）
    "success_bg": "#ECF6F0",
    "table_alt": "#F8FAF6",      # 表格斑马纹
    "table_sel": "#DCEBE2",      # 表格选中行
}

FONT_FAMILY = "PingFang SC" if sys.platform == "darwin" else "Microsoft YaHei UI"

CATEGORIES = ["肉类 Meats", "蔬菜 Vegetables", "调料 Seasonings"]

COLUMNS = [
    ("id", "编号", 55),
    ("name", "食材名称", 120),
    ("category", "品类", 110),
    ("qty", "库存量", 75),
    ("unit", "单位", 55),
    ("min_stock", "警戒线", 70),
    ("purchase_date", "购买时间", 95),
    ("shelf_life", "保质期(天)", 80),
    ("expiry_date", "过期时间", 95),
    ("supplier", "供应商", 115),
    ("purchaser", "采购人", 80),
    ("notes", "食品备注信息", 150),
    ("status", "状态预警", 110),
]


def today_str(offset_days=0):
    return (dt.date.today() + dt.timedelta(days=offset_days)).strftime("%Y-%m-%d")


class FreshKitchenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🌿 后厨鲜材管家 · Kitchen Freshness & Inventory")
        self.geometry("1340x860")
        self.minsize(1160, 760)
        self.configure(bg=PALETTE["bg_main"])

        # 演示数据（后续将直接对接 MySQL 数据库）
        self.records = self._create_seed_data()
        self.next_id = max(r["id"] for r in self.records) + 1
        self.selected_record_id = None
        self.current_side_key = "all"

        self._setup_styles()
        self._build_layout()
        self._refresh_all_views()

    def _create_seed_data(self):
        return [
            {
                "id": 1, "name": "雪花肥牛卷", "category": "肉类 Meats",
                "qty": 12.5, "unit": "kg", "min_stock": 5.0,
                "purchase_date": today_str(-2), "shelf_life": 14,
                "expiry_date": today_str(12), "supplier": "牧原鲜肉直供",
                "purchaser": "张师傅", "notes": "-18℃冷冻保存，火锅主打"
            },
            {
                "id": 2, "name": "散养三黄鸡", "category": "肉类 Meats",
                "qty": 3.0, "unit": "kg", "min_stock": 6.0,
                "purchase_date": today_str(-1), "shelf_life": 5,
                "expiry_date": today_str(4), "supplier": "绿野生态农场",
                "purchaser": "李采购", "notes": "库存不足需补货，白切鸡用"
            },
            {
                "id": 3, "name": "有机小青菜", "category": "蔬菜 Vegetables",
                "qty": 8.0, "unit": "kg", "min_stock": 4.0,
                "purchase_date": today_str(-5), "shelf_life": 4,
                "expiry_date": today_str(-1), "supplier": "晨露蔬菜合作社",
                "purchaser": "王小美", "notes": "昨日未用完，叶片发黄需清理"
            },
            {
                "id": 4, "name": "鲜嫩芦笋", "category": "蔬菜 Vegetables",
                "qty": 4.5, "unit": "kg", "min_stock": 3.0,
                "purchase_date": today_str(-1), "shelf_life": 3,
                "expiry_date": today_str(2), "supplier": "晨露蔬菜合作社",
                "purchaser": "王小美", "notes": "保湿冷藏，优先出菜"
            },
            {
                "id": 5, "name": "特级生抽酱油", "category": "调料 Seasonings",
                "qty": 2.0, "unit": "桶", "min_stock": 4.0,
                "purchase_date": today_str(-30), "shelf_life": 365,
                "expiry_date": today_str(335), "supplier": "海味调味品行",
                "purchaser": "张师傅", "notes": "5L餐饮装，低于4桶需下单"
            },
            {
                "id": 6, "name": "云南小米辣", "category": "调料 Seasonings",
                "qty": 3.5, "unit": "kg", "min_stock": 2.0,
                "purchase_date": today_str(-8), "shelf_life": 7,
                "expiry_date": today_str(-1), "supplier": "西南干杂调料",
                "purchaser": "李采购", "notes": "已过期，检查是否变质"
            },
            {
                "id": 7, "name": "精品五花肉", "category": "肉类 Meats",
                "qty": 15.0, "unit": "kg", "min_stock": 8.0,
                "purchase_date": today_str(0), "shelf_life": 7,
                "expiry_date": today_str(7), "supplier": "牧原鲜肉直供",
                "purchaser": "张师傅", "notes": "今日早市新到，红烧肉备料"
            },
        ]

    def _setup_styles(self):
        style = ttk.Style(self)
        # clam 主题在 macOS 上可以完美呈现自定义背景色与选项卡配色
        style.theme_use("clam")

        style.configure(".", font=(FONT_FAMILY, 11), foreground=PALETTE["text_dark"])
        style.configure("Main.TFrame", background=PALETTE["bg_main"])
        style.configure("Card.TFrame", background=PALETTE["card_bg"])

        # 按钮样式
        style.configure(
            "Primary.TButton",
            background=PALETTE["primary"],
            foreground="#FFFFFF",
            borderwidth=0,
            padding=(14, 7),
            font=(FONT_FAMILY, 11, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[("active", PALETTE["primary_hover"]), ("pressed", PALETTE["primary_hover"])],
        )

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

        # Notebook 选项卡样式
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

        # Treeview 表格样式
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

    def _build_layout(self):
        # 左侧边栏
        self.sidebar = tk.Frame(self, bg=PALETTE["bg_sidebar"], width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self._build_sidebar()

        # 右侧主内容区
        self.main_area = tk.Frame(self, bg=PALETTE["bg_main"])
        self.main_area.pack(side="right", fill="both", expand=True, padx=22, pady=18)

        self._build_top_header()
        self._build_entry_card()
        self._build_tables_card()

    def _build_sidebar(self):
        brand_frame = tk.Frame(self.sidebar, bg=PALETTE["bg_sidebar"])
        brand_frame.pack(fill="x", padx=20, pady=(24, 18))

        tk.Label(
            brand_frame, text="🌿 FreshPantry",
            bg=PALETTE["bg_sidebar"], fg="#FFFFFF",
            font=(FONT_FAMILY, 17, "bold"), anchor="w"
        ).pack(fill="x")
        tk.Label(
            brand_frame, text="后厨食材鲜度与采购台账",
            bg=PALETTE["bg_sidebar"], fg=PALETTE["accent_mint"],
            font=(FONT_FAMILY, 10), anchor="w"
        ).pack(fill="x", pady=(3, 0))

        tk.Frame(self.sidebar, bg="#3E584B", height=1).pack(fill="x", padx=18, pady=(0, 14))

        tk.Label(
            self.sidebar, text="  工作台与分类分表",
            bg=PALETTE["bg_sidebar"], fg="#9BB5A6",
            font=(FONT_FAMILY, 9, "bold"), anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 6))

        self.side_buttons = {}
        nav_items = [
            ("all", "📝 录入与全部台账", None),
            ("肉类 Meats", "🥩 肉类食材表", 0),
            ("蔬菜 Vegetables", "🥬 蔬菜食材表", 1),
            ("调料 Seasonings", "🧂 调料干货表", 2),
            ("expired", "⏰ 过期 / 临期表", 3),
            ("low_stock", "📉 库存告急表", 4),
        ]

        for key, label, tab_idx in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=label,
                bg=PALETTE["bg_sidebar"],
                fg="#E8F0EB",
                activebackground=PALETTE["bg_side_hover"],
                activeforeground="#FFFFFF",
                relief="flat",
                bd=0,
                anchor="w",
                padx=18,
                pady=10,
                font=(FONT_FAMILY, 11),
                cursor="hand2",
                command=lambda k=key, t=tab_idx: self._on_sidebar_click(k, t),
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.side_buttons[key] = btn

        self._highlight_sidebar("all")

        # 侧边栏底部提示区
        bottom_box = tk.Frame(self.sidebar, bg="#23362D", padx=14, pady=12)
        bottom_box.pack(side="bottom", fill="x", padx=14, pady=18)
        tk.Label(
            bottom_box, text="● 界面风格预览模式",
            bg="#23362D", fg=PALETTE["accent_mint"],
            font=(FONT_FAMILY, 10, "bold"), anchor="w"
        ).pack(fill="x")
        tk.Label(
            bottom_box,
            text="已支持单条录入、CSV/Excel\n批量导入与自动过期/低库分流",
            bg="#23362D", fg="#B8C9BF",
            font=(FONT_FAMILY, 9), justify="left", anchor="w"
        ).pack(fill="x", pady=(4, 0))

    def _highlight_sidebar(self, active_key):
        self.current_side_key = active_key
        for k, btn in self.side_buttons.items():
            if k == active_key:
                btn.configure(bg=PALETTE["bg_side_hover"], fg="#FFFFFF", font=(FONT_FAMILY, 11, "bold"))
            else:
                btn.configure(bg=PALETTE["bg_sidebar"], fg="#DCE7E0", font=(FONT_FAMILY, 11))

    def _on_sidebar_click(self, key, tab_idx):
        self._highlight_sidebar(key)
        if tab_idx is not None:
            self.table_notebook.select(tab_idx)

    def _build_top_header(self):
        header = tk.Frame(self.main_area, bg=PALETTE["bg_main"])
        header.pack(fill="x", pady=(0, 12))

        left = tk.Frame(header, bg=PALETTE["bg_main"])
        left.pack(side="left")
        tk.Label(
            left, text="后厨食材录入与实时预警中心",
            bg=PALETTE["bg_main"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 18, "bold")
        ).pack(anchor="w")
        tk.Label(
            left, text="上方支持单条精确录入或表格批量导入，下方按品类与预警状态实时分表展示",
            bg=PALETTE["bg_main"], fg=PALETTE["text_muted"],
            font=(FONT_FAMILY, 10)
        ).pack(anchor="w", pady=(2, 0))

        # 右上角三个小清新 KPI 胶囊卡片
        kpi_box = tk.Frame(header, bg=PALETTE["bg_main"])
        kpi_box.pack(side="right")

        self.kpi_total_var = tk.StringVar(value="0")
        self.kpi_exp_var = tk.StringVar(value="0")
        self.kpi_low_var = tk.StringVar(value="0")

        self._make_kpi_pill(kpi_box, "在库总数", self.kpi_total_var, PALETTE["success_bg"], PALETTE["success"])
        self._make_kpi_pill(kpi_box, "过期 / 临期", self.kpi_exp_var, PALETTE["danger_bg"], PALETTE["danger"])
        self._make_kpi_pill(kpi_box, "库存告急", self.kpi_low_var, PALETTE["warning_bg"], PALETTE["warning"])

    def _make_kpi_pill(self, parent, title, var, bg, fg):
        pill = tk.Frame(parent, bg=bg, padx=14, pady=6, highlightbackground=PALETTE["card_border"], highlightthickness=1)
        pill.pack(side="left", padx=(8, 0))
        tk.Label(pill, text=title, bg=bg, fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)).pack()
        tk.Label(pill, textvariable=var, bg=bg, fg=fg, font=(FONT_FAMILY, 14, "bold")).pack()

    def _make_card(self, parent):
        outer = tk.Frame(
            parent,
            bg=PALETTE["card_bg"],
            highlightbackground=PALETTE["card_border"],
            highlightthickness=1,
            padx=18,
            pady=14,
        )
        return outer

    def _build_entry_card(self):
        card = self._make_card(self.main_area)
        card.pack(fill="x", pady=(0, 14))

        # 卡片顶部模式切换
        top_bar = tk.Frame(card, bg=PALETTE["card_bg"])
        top_bar.pack(fill="x", pady=(0, 10))

        tk.Label(
            top_bar, text="🌱 食材信息录入系统",
            bg=PALETTE["card_bg"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 13, "bold")
        ).pack(side="left")

        mode_frame = tk.Frame(top_bar, bg=PALETTE["card_bg"])
        mode_frame.pack(side="right")

        self.entry_mode = tk.StringVar(value="single")
        self.btn_mode_single = ttk.Button(
            mode_frame, text="✏️ 单个食材录入", style="Primary.TButton",
            command=lambda: self._switch_entry_mode("single")
        )
        self.btn_mode_single.pack(side="left", padx=(0, 6))

        self.btn_mode_batch = ttk.Button(
            mode_frame, text="📊 Excel / CSV 批量录入", style="Soft.TButton",
            command=lambda: self._switch_entry_mode("batch")
        )
        self.btn_mode_batch.pack(side="left")

        # 容器：单个录入 vs 批量录入
        self.entry_container = tk.Frame(card, bg=PALETTE["card_bg"])
        self.entry_container.pack(fill="x")

        self._build_single_entry_panel()
        self._build_batch_entry_panel()
        self._switch_entry_mode("single")

    def _build_single_entry_panel(self):
        self.single_panel = tk.Frame(self.entry_container, bg=PALETTE["card_bg"])

        # 定义表单变量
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
        self.var_notes = tk.StringVar()

        # 绑定购买时间/保质期自动算过期时间
        self.var_purchase_date.trace_add("write", self._auto_calc_expiry)
        self.var_shelf_life.trace_add("write", self._auto_calc_expiry)

        grid = tk.Frame(self.single_panel, bg=PALETTE["card_bg"])
        grid.pack(fill="x")

        for col in range(6):
            grid.columnconfigure(col, weight=1)

        def add_field(row, col, label_text, widget_fn, colspan=1):
            cell = tk.Frame(grid, bg=PALETTE["card_bg"])
            cell.grid(row=row, column=col, columnspan=colspan, sticky="ew", padx=6, pady=4)
            tk.Label(
                cell, text=label_text, bg=PALETTE["card_bg"],
                fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9, "bold"), anchor="w"
            ).pack(fill="x")
            w = widget_fn(cell)
            w.pack(fill="x", pady=(2, 0))
            return w

        def make_entry(parent, var):
            return tk.Entry(
                parent, textvariable=var, bg=PALETTE["input_bg"], fg=PALETTE["text_dark"],
                relief="solid", bd=1, highlightthickness=0, font=(FONT_FAMILY, 10)
            )

        # 第一行
        add_field(0, 0, "食材名称 *", lambda p: make_entry(p, self.var_name))
        add_field(0, 1, "归属品类表 *", lambda p: ttk.Combobox(p, textvariable=self.var_category, values=CATEGORIES, state="readonly"))
        add_field(0, 2, "入库数量 *", lambda p: make_entry(p, self.var_qty))
        add_field(0, 3, "单位", lambda p: ttk.Combobox(p, textvariable=self.var_unit, values=["kg", "g", "盒", "袋", "桶", "瓶", "个"]))
        add_field(0, 4, "库存警戒线 *", lambda p: make_entry(p, self.var_min_stock))
        add_field(0, 5, "购买时间 (YYYY-MM-DD)", lambda p: make_entry(p, self.var_purchase_date))

        # 第二行
        add_field(1, 0, "保质期时长 (天)", lambda p: make_entry(p, self.var_shelf_life))
        add_field(1, 1, "过期时间 (自动推算/可改)", lambda p: make_entry(p, self.var_expiry_date))
        add_field(1, 2, "供应商 *", lambda p: make_entry(p, self.var_supplier))
        add_field(1, 3, "采购人 *", lambda p: make_entry(p, self.var_purchaser))
        add_field(1, 4, "食品备注信息 (储存要求/用途等)", lambda p: make_entry(p, self.var_notes), colspan=2)

        # 按钮行
        btn_row = tk.Frame(self.single_panel, bg=PALETTE["card_bg"])
        btn_row.pack(fill="x", pady=(10, 0), padx=6)

        self.edit_hint_var = tk.StringVar(value="提示：填写后直接入库，或点击下方表格任意行进行修改 / 删除")
        tk.Label(
            btn_row, textvariable=self.edit_hint_var,
            bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)
        ).pack(side="left")

        ttk.Button(btn_row, text="🧹 清空重填", style="Soft.TButton", command=self._clear_form).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="🗑️ 删除选中", style="Danger.TButton", command=self._delete_selected).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="🔄 保存修改", style="Soft.TButton", command=self._update_selected).pack(side="right", padx=(6, 0))
        ttk.Button(btn_row, text="✨ 添加入库", style="Primary.TButton", command=self._add_record).pack(side="right")

    def _build_batch_entry_panel(self):
        self.batch_panel = tk.Frame(self.entry_container, bg="#F8FAF6", padx=18, pady=16,
                                    highlightbackground=PALETTE["card_border"], highlightthickness=1)

        tk.Label(
            self.batch_panel,
            text="批量导入采购台账（自动按品类分入肉类 / 蔬菜 / 调料表，并自动识别过期与库存告急）",
            bg="#F8FAF6", fg=PALETTE["text_dark"], font=(FONT_FAMILY, 11, "bold")
        ).pack(anchor="w")

        excel_tip = "支持 .csv 与 .xlsx (Excel)" if HAS_OPENPYXL else "当前支持 .csv（Excel 另存为 CSV 即可，安装 openpyxl 后可直接读 .xlsx）"
        tk.Label(
            self.batch_panel,
            text=f"所需字段列：食材名称, 品类, 数量, 单位, 警戒线, 购买时间, 保质期天数, 过期时间, 供应商, 采购人, 备注  |  {excel_tip}",
            bg="#F8FAF6", fg=PALETTE["text_muted"], font=(FONT_FAMILY, 9)
        ).pack(anchor="w", pady=(4, 12))

        btns = tk.Frame(self.batch_panel, bg="#F8FAF6")
        btns.pack(fill="x")

        ttk.Button(btns, text="📥 导出标准导入模板 (CSV)", style="Soft.TButton", command=self._export_template).pack(side="left", padx=(0, 10))
        ttk.Button(btns, text="📂 选择文件并批量导入", style="Primary.TButton", command=self._import_file).pack(side="left")

        self.batch_status_var = tk.StringVar(value="尚未执行批量导入")
        tk.Label(
            btns, textvariable=self.batch_status_var,
            bg="#F8FAF6", fg=PALETTE["primary"], font=(FONT_FAMILY, 10)
        ).pack(side="left", padx=14)

    def _switch_entry_mode(self, mode):
        self.entry_mode.set(mode)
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

    def _build_tables_card(self):
        card = self._make_card(self.main_area)
        card.pack(fill="both", expand=True)

        # 顶部标题 + 搜索栏
        bar = tk.Frame(card, bg=PALETTE["card_bg"])
        bar.pack(fill="x", pady=(0, 8))

        tk.Label(
            bar, text="📋 分类分表与实时预警看板",
            bg=PALETTE["card_bg"], fg=PALETTE["text_dark"],
            font=(FONT_FAMILY, 13, "bold")
        ).pack(side="left")

        search_box = tk.Frame(bar, bg=PALETTE["card_bg"])
        search_box.pack(side="right")
        tk.Label(search_box, text="🔍 关键词搜索：", bg=PALETTE["card_bg"], fg=PALETTE["text_muted"], font=(FONT_FAMILY, 10)).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_all_views())
        tk.Entry(
            search_box, textvariable=self.search_var, width=26,
            bg=PALETTE["input_bg"], fg=PALETTE["text_dark"], relief="solid", bd=1, font=(FONT_FAMILY, 10)
        ).pack(side="left")

        # 选项卡 Notebook
        self.table_notebook = ttk.Notebook(card, style="Fresh.TNotebook")
        self.table_notebook.pack(fill="both", expand=True)

        self.trees = {}
        tabs_meta = [
            ("肉类 Meats", "  🥩 肉类表  "),
            ("蔬菜 Vegetables", "  🥬 蔬菜表  "),
            ("调料 Seasonings", "  🧂 调料表  "),
            ("expired", "  ⏰ 过期/临期食品表  "),
            ("low_stock", "  📉 库存告急表  "),
        ]

        for key, tab_text in tabs_meta:
            frame = tk.Frame(self.table_notebook, bg="#FFFFFF", pady=6)
            self.table_notebook.add(frame, text=tab_text)
            tree = self._create_treeview(frame)
            self.trees[key] = tree

    def _create_treeview(self, parent):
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

        tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        return tree

    # ==========================================
    # 业务逻辑：自动算过期、状态判定、增删改查、导入导出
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
        is_low = rec["qty"] <= rec["min_stock"]

        try:
            exp = dt.datetime.strptime(rec["expiry_date"], "%Y-%m-%d").date()
            days_left = (exp - today).days
            if days_left < 0:
                is_expired = True
                is_expired_or_soon = True
                exp_label = f"🔴 已过期{-days_left}天"
            elif days_left <= 2:
                is_expired_or_soon = True
                exp_label = f"🟠 剩{days_left}天临期"
            else:
                exp_label = ""
        except ValueError:
            exp_label = ""

        if is_expired:
            status = exp_label
            tag = "expired"
        elif is_expired_or_soon and is_low:
            status = f"{exp_label} & 告急"
            tag = "expiring"
        elif is_expired_or_soon:
            status = exp_label
            tag = "expiring"
        elif is_low:
            status = "🟡 库存告急"
            tag = "low"
        else:
            status = "🟢 新鲜充足"
            tag = "normal"

        return is_expired_or_soon, is_low, status, tag

    def _refresh_all_views(self):
        kw = self.search_var.get().strip().lower()

        def match_kw(r):
            if not kw:
                return True
            haystack = " ".join(str(r[k]) for k in ("name", "category", "supplier", "purchaser", "notes")).lower()
            return kw in haystack

        exp_count = 0
        low_count = 0
        for r in self.records:
            is_exp, is_low, _, _ = self._compute_flags(r)
            if is_exp:
                exp_count += 1
            if is_low:
                low_count += 1

        self.kpi_total_var.set(str(len(self.records)))
        self.kpi_exp_var.set(str(exp_count))
        self.kpi_low_var.set(str(low_count))

        # 更新侧边栏预警数字
        self.side_buttons["expired"].configure(text=f"⏰ 过期 / 临期表 ({exp_count})")
        self.side_buttons["low_stock"].configure(text=f"📉 库存告急表 ({low_count})")

        # 填充 5 个表格
        for key, tree in self.trees.items():
            for item in tree.get_children():
                tree.delete(item)

            filtered = []
            for r in self.records:
                if not match_kw(r):
                    continue
                is_exp, is_low, status, tag = self._compute_flags(r)
                if key in CATEGORIES and r["category"] == key:
                    filtered.append((r, status, tag))
                elif key == "expired" and is_exp:
                    filtered.append((r, status, tag))
                elif key == "low_stock" and is_low:
                    filtered.append((r, status, tag))

            for idx, (r, status, tag) in enumerate(filtered):
                row_tag = tag if tag != "normal" else ("even" if idx % 2 == 0 else "odd")
                values = (
                    r["id"], r["name"], r["category"], r["qty"], r["unit"],
                    r["min_stock"], r["purchase_date"], r["shelf_life"],
                    r["expiry_date"], r["supplier"], r["purchaser"], r["notes"], status
                )
                tree.insert("", "end", values=values, tags=(row_tag,))

    def _collect_form_data(self):
        name = self.var_name.get().strip()
        supplier = self.var_supplier.get().strip()
        purchaser = self.var_purchaser.get().strip()
        if not name or not supplier or not purchaser:
            messagebox.showwarning("信息不完整", "请至少填写：食材名称、供应商、采购人！")
            return None
        try:
            qty = float(self.var_qty.get().strip())
            min_stock = float(self.var_min_stock.get().strip())
            shelf_life = int(self.var_shelf_life.get().strip())
            dt.datetime.strptime(self.var_purchase_date.get().strip(), "%Y-%m-%d")
            dt.datetime.strptime(self.var_expiry_date.get().strip(), "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("格式有误", "请检查数量、警戒线、保质期是否为数字，日期格式是否为 YYYY-MM-DD。")
            return None

        return {
            "name": name,
            "category": self.var_category.get(),
            "qty": qty,
            "unit": self.var_unit.get().strip() or "kg",
            "min_stock": min_stock,
            "purchase_date": self.var_purchase_date.get().strip(),
            "shelf_life": shelf_life,
            "expiry_date": self.var_expiry_date.get().strip(),
            "supplier": supplier,
            "purchaser": purchaser,
            "notes": self.var_notes.get().strip(),
        }

    def _add_record(self):
        data = self._collect_form_data()
        if not data:
            return
        data["id"] = self.next_id
        self.next_id += 1
        self.records.insert(0, data)
        self._refresh_all_views()
        self._clear_form()
        # 自动切到刚录入的品类选项卡
        if data["category"] in CATEGORIES:
            self.table_notebook.select(CATEGORIES.index(data["category"]))

    def _on_tree_select(self, event):
        tree = event.widget
        sel = tree.selection()
        if not sel:
            return
        values = tree.item(sel[0], "values")
        if not values:
            return
        rec_id = int(values[0])
        rec = next((r for r in self.records if r["id"] == rec_id), None)
        if not rec:
            return
        self.selected_record_id = rec_id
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
        self.var_notes.set(rec["notes"])
        self.edit_hint_var.set(f"当前正在编辑：#{rec_id} {rec['name']}")
        self._switch_entry_mode("single")

    def _update_selected(self):
        if self.selected_record_id is None:
            messagebox.showinfo("提示", "请先在下方表格中点击选中要修改的一行记录。")
            return
        data = self._collect_form_data()
        if not data:
            return
        for r in self.records:
            if r["id"] == self.selected_record_id:
                r.update(data)
                break
        self._refresh_all_views()
        self._clear_form()

    def _delete_selected(self):
        if self.selected_record_id is None:
            messagebox.showinfo("提示", "请先在下方表格中点击选中要删除的一行记录。")
            return
        if not messagebox.askyesno("确认删除", f"确定要删除编号 #{self.selected_record_id} 的记录吗？"):
            return
        self.records = [r for r in self.records if r["id"] != self.selected_record_id]
        self._refresh_all_views()
        self._clear_form()

    def _clear_form(self):
        self.selected_record_id = None
        self.var_name.set("")
        self.var_qty.set("10")
        self.var_min_stock.set("5")
        self.var_purchase_date.set(today_str(0))
        self.var_shelf_life.set("7")
        self.var_supplier.set("")
        self.var_purchaser.set("")
        self.var_notes.set("")
        self.edit_hint_var.set("提示：填写后直接入库，或点击下方表格任意行进行修改 / 删除")

    def _export_template(self):
        path = filedialog.asksaveasfilename(
            title="保存批量导入模板",
            defaultextension=".csv",
            initialfile="后厨食材批量导入模板.csv",
            filetypes=[("CSV 文件", "*.csv")],
        )
        if not path:
            return
        headers = ["食材名称", "品类", "数量", "单位", "警戒线", "购买时间", "保质期天数", "过期时间", "供应商", "采购人", "备注"]
        sample_rows = [
            ["挪威三文鱼", "肉类 Meats", "6", "kg", "4", today_str(0), "3", today_str(3), "海鲜直供", "张师傅", "冰鲜0-4度"],
            ["有机西红柿", "蔬菜 Vegetables", "2", "kg", "5", today_str(-2), "5", today_str(3), "晨露蔬菜", "王小美", "库存不足待补"],
            ["花椒粒", "调料 Seasonings", "3", "袋", "2", today_str(-40), "30", today_str(-10), "西南干杂", "李采购", "示例过期调料"],
        ]
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(sample_rows)
        messagebox.showinfo("导出成功", f"模板已保存到：\n{path}\n可直接用 Excel 打开编辑后导入！")

    def _normalize_category(self, raw):
        raw = str(raw).strip()
        if "肉" in raw or "meat" in raw.lower():
            return "肉类 Meats"
        if "菜" in raw or "veg" in raw.lower():
            return "蔬菜 Vegetables"
        return "调料 Seasonings"

    def _import_file(self):
        filetypes = [("CSV / Excel 文件", "*.csv *.xlsx")] if HAS_OPENPYXL else [("CSV 文件", "*.csv")]
        path = filedialog.askopenfilename(title="选择批量导入文件", filetypes=filetypes)
        if not path:
            return

        ext = os.path.splitext(path)[1].lower()
        rows = []
        try:
            if ext == ".csv":
                with open(path, "r", encoding="utf-8-sig") as f:
                    reader = csv.reader(f)
                    all_rows = list(reader)
                    rows = all_rows[1:] if len(all_rows) > 1 else []
            elif ext == ".xlsx" and HAS_OPENPYXL:
                wb = openpyxl.load_workbook(path, data_only=True)
                ws = wb.active
                all_rows = list(ws.iter_rows(values_only=True))
                rows = all_rows[1:] if len(all_rows) > 1 else []
            else:
                messagebox.showwarning("提示", "请先将 Excel 另存为 .csv，或安装 openpyxl！")
                return
        except Exception as e:
            messagebox.showerror("读取失败", f"读取文件出错：{e}")
            return

        imported = 0
        for row in rows:
            if not row or not row[0]:
                continue
            try:
                name = str(row[0]).strip()
                category = self._normalize_category(row[1] if len(row) > 1 else "")
                qty = float(row[2]) if len(row) > 2 and row[2] not in (None, "") else 0.0
                unit = str(row[3]).strip() if len(row) > 3 and row[3] else "kg"
                min_stock = float(row[4]) if len(row) > 4 and row[4] not in (None, "") else 5.0
                p_date = str(row[5]).strip()[:10] if len(row) > 5 and row[5] else today_str(0)
                shelf_life = int(row[6]) if len(row) > 6 and row[6] not in (None, "") else 7
                exp_date = str(row[7]).strip()[:10] if len(row) > 7 and row[7] else today_str(shelf_life)
                supplier = str(row[8]).strip() if len(row) > 8 and row[8] else "默认供应商"
                purchaser = str(row[9]).strip() if len(row) > 9 and row[9] else "后厨采购"
                notes = str(row[10]).strip() if len(row) > 10 and row[10] else ""

                self.records.insert(0, {
                    "id": self.next_id, "name": name, "category": category,
                    "qty": qty, "unit": unit, "min_stock": min_stock,
                    "purchase_date": p_date, "shelf_life": shelf_life,
                    "expiry_date": exp_date, "supplier": supplier,
                    "purchaser": purchaser, "notes": notes,
                })
                self.next_id += 1
                imported += 1
            except Exception:
                continue

        self._refresh_all_views()
        self.batch_status_var.set(f"✅ 成功导入 {imported} 条记录！")
        messagebox.showinfo("导入完成", f"成功批量导入 {imported} 条食材记录，已自动分表并更新预警看板！")


if __name__ == "__main__":
    app = FreshKitchenApp()
    app.mainloop()