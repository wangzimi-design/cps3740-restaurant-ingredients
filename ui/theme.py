from tkinter import ttk

BACKGROUND = '#f3f5f7'
SURFACE = '#ffffff'
TEXT = '#1b2636'
MUTED = '#44576c'
NAVIGATION = '#182638'
NAV_TEXT = '#f0f4f8'
NAV_HOVER = '#30455c'
ACCENT = '#155e75'
ACCENT_HOVER = '#104d60'
ERROR = '#a4262c'
SPACING = 8
PAGE_PAD = 24
FONT = ('Segoe UI', 10)


def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use('clam')
    root.configure(background=BACKGROUND)
    style.configure('.', font=FONT, background=BACKGROUND, foreground=TEXT)
    style.configure('TFrame', background=BACKGROUND)
    style.configure('TLabel', background=BACKGROUND, foreground=TEXT)
    style.configure('Header.TLabel', font=('Segoe UI', 10, 'bold'), foreground=MUTED)
    style.configure('Title.TLabel', font=('Segoe UI', 22, 'bold'))
    style.configure('Muted.TLabel', foreground=MUTED)
    style.configure('Error.TLabel', foreground=ERROR)
    style.configure('Status.TLabel', background='#e5eaf0', foreground=TEXT, padding=(PAGE_PAD, SPACING))
    style.configure('ErrorStatus.TLabel', background='#f9e5e6', foreground=ERROR, padding=(PAGE_PAD, SPACING))
    style.configure('Sidebar.TFrame', background=NAVIGATION)
    style.configure('Brand.TLabel', background=NAVIGATION, foreground=NAV_TEXT,
                    padding=(SPACING * 2, SPACING), font=('Segoe UI', 12, 'bold'))
    style.configure('Nav.TButton', anchor='w', background=NAVIGATION, foreground=NAV_TEXT,
                    padding=(SPACING * 2, SPACING), borderwidth=0)
    style.map('Nav.TButton', background=[('active', NAV_HOVER), ('focus', NAV_HOVER)])
    style.configure('SelectedNav.TButton', anchor='w', background=ACCENT, foreground=SURFACE,
                    padding=(SPACING * 2, SPACING), borderwidth=0)
    style.map('SelectedNav.TButton', background=[('active', ACCENT_HOVER), ('focus', ACCENT_HOVER)])
    style.configure('TButton', padding=(SPACING, 5))
    style.configure('Primary.TButton', background=ACCENT, foreground=SURFACE)
    style.map('Primary.TButton', background=[('disabled', '#c7cdd4'), ('active', ACCENT_HOVER)])
    style.configure('Treeview', background=SURFACE, fieldbackground=SURFACE, rowheight=29)
    style.configure('Treeview.Heading', background='#e5eaf0', font=('Segoe UI', 10, 'bold'))
    style.map('Treeview', background=[('selected', ACCENT)], foreground=[('selected', SURFACE)])
