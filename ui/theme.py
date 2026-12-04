import sys
from tkinter import ttk

BACKGROUND = '#F4F6F0'       # Warm Oat Mist
SURFACE = '#FFFFFF'          # Crisp Card White
BORDER = '#DCE4D9'           # Soft Sage Border
TEXT = '#223029'             # Charcoal Forest
MUTED = '#6B7C73'            # Sage Slate
NAVIGATION = '#283C33'       # Deep Forest Sage Sidebar
NAV_TEXT = '#DCE7E0'
NAV_HOVER = '#31493E'
ACCENT = '#4A7C63'           # Eucalyptus Green
ACCENT_HOVER = '#3B6650'
SOFT_BTN = '#EBF2EC'
SOFT_BTN_FG = '#2D4D3D'
DANGER = '#C85A48'
DANGER_BG = '#FDF0ED'
WARNING = '#C88A2E'
WARNING_BG = '#FEF6E7'
SUCCESS = '#3D7A5A'
SUCCESS_BG = '#ECF6F0'
ERROR = '#C85A48'
SPACING = 8
PAGE_PAD = 22
FONT_FAMILY = 'Helvetica Neue' if sys.platform == 'darwin' else 'Segoe UI'
FONT = (FONT_FAMILY, 10)


def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use('clam')
    root.configure(background=BACKGROUND)
    style.configure('.', font=FONT, background=BACKGROUND, foreground=TEXT)
    style.configure('TFrame', background=BACKGROUND)
    style.configure('Card.TFrame', background=SURFACE)
    style.configure('TLabel', background=BACKGROUND, foreground=TEXT)
    style.configure('Card.TLabel', background=SURFACE, foreground=TEXT)
    style.configure('Header.TLabel', font=(FONT_FAMILY, 10, 'bold'), foreground=MUTED)
    style.configure('Title.TLabel', font=(FONT_FAMILY, 20, 'bold'), foreground=TEXT)
    style.configure('Muted.TLabel', foreground=MUTED)
    style.configure('Error.TLabel', foreground=ERROR)
    style.configure('Status.TLabel', background='#E7EDE4', foreground=TEXT, padding=(PAGE_PAD, SPACING))
    style.configure('ErrorStatus.TLabel', background=DANGER_BG, foreground=DANGER, padding=(PAGE_PAD, SPACING))

    style.configure('Sidebar.TFrame', background=NAVIGATION)
    style.configure('Brand.TLabel', background=NAVIGATION, foreground='#FFFFFF',
                    padding=(SPACING * 2, SPACING), font=(FONT_FAMILY, 13, 'bold'))
    style.configure('Nav.TButton', anchor='w', background=NAVIGATION, foreground=NAV_TEXT,
                    padding=(SPACING * 2, 9), borderwidth=0, font=(FONT_FAMILY, 10))
    style.map('Nav.TButton', background=[('active', NAV_HOVER), ('focus', NAV_HOVER)],
              foreground=[('active', '#FFFFFF')])
    style.configure('SelectedNav.TButton', anchor='w', background='#385346', foreground='#FFFFFF',
                    padding=(SPACING * 2, 9), borderwidth=0, font=(FONT_FAMILY, 10, 'bold'))
    style.map('SelectedNav.TButton', background=[('active', '#385346'), ('focus', '#385346')])

    style.configure('TButton', padding=(12, 6), background=SOFT_BTN, foreground=SOFT_BTN_FG, borderwidth=0)
    style.map('TButton', background=[('active', '#DAE8DD'), ('disabled', '#EAEFEA')],
              foreground=[('disabled', '#9AA89F')])
    style.configure('Primary.TButton', background=ACCENT, foreground='#FFFFFF', font=(FONT_FAMILY, 10, 'bold'))
    style.map('Primary.TButton', background=[('disabled', '#C7D3CB'), ('active', ACCENT_HOVER)])
    style.configure('Danger.TButton', background=DANGER_BG, foreground=DANGER)
    style.map('Danger.TButton', background=[('active', '#FADBD5'), ('disabled', '#F5EAE8')])

    style.configure('TCombobox', fieldbackground='#FAFCF9', background='#EDF2EC', foreground=TEXT)
    style.configure('TEntry', fieldbackground='#FAFCF9', foreground=TEXT)

    style.configure('TNotebook', background=SURFACE, borderwidth=0)
    style.configure('TNotebook.Tab', background='#EEF2EC', foreground=MUTED, padding=(14, 7), borderwidth=0)
    style.map('TNotebook.Tab', background=[('selected', ACCENT), ('active', '#E0E8DE')],
              foreground=[('selected', '#FFFFFF'), ('active', TEXT)])

    style.configure('Treeview', background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
                    rowheight=30, borderwidth=0, font=(FONT_FAMILY, 10))
    style.configure('Treeview.Heading', background='#EDF2EC', foreground=TEXT,
                    relief='flat', padding=(6, 6), font=(FONT_FAMILY, 10, 'bold'))
    style.map('Treeview', background=[('selected', '#DCEBE2')], foreground=[('selected', TEXT)])