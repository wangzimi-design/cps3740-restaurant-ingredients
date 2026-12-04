from tkinter import ttk


class StatusBar(ttk.Label):
    def __init__(self, parent):
        super().__init__(parent, text='Ready.', style='Status.TLabel', anchor='w')

    def show(self, message, *, error=False):
        self.configure(text=message, style='ErrorStatus.TLabel' if error else 'Status.TLabel')
