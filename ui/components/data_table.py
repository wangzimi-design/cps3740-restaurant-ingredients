from tkinter import ttk


class DataTable(ttk.Frame):
    def __init__(self, parent, columns, *, key):
        super().__init__(parent)
        self.columns = tuple(name for name, _, _ in columns)
        self.key = key
        self.tree = ttk.Treeview(self, columns=self.columns, show='headings', selectmode='browse')
        for name, title, width in columns:
            self.tree.heading(name, text=title)
            self.tree.column(name, width=width, minwidth=min(width, 75), stretch=(name != key))
        vertical = ttk.Scrollbar(self, orient='vertical', command=self.tree.yview)
        horizontal = ttk.Scrollbar(self, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        vertical.grid(row=0, column=1, sticky='ns')
        horizontal.grid(row=1, column=0, sticky='ew')
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

    def set_rows(self, records):
        self.tree.delete(*self.tree.get_children())
        for record in records:
            values = [record[name] if record.get(name) is not None else '' for name in self.columns]
            self.tree.insert('', 'end', iid=str(record[self.key]), values=values)

    def selected_key(self):
        selected = self.tree.selection()
        return selected[0] if selected else None
