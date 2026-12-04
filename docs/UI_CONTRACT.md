# UI contract

The main form opens directly on Dashboard. An English page title and application header sit above content, the dark sidebar lists the nine routes, and a status bar spans the bottom. `ui/theme.py` owns the palette, font, styles, and spacing. Use grid weights or expandable pack regions for content. Test resizing at 850×540 and at the default 1080×680.

| Shared interface | Usage |
| --- | --- |
| `MainWindow.show_page(title)` | Open an English route from `MainWindow.pages`. Routes create a new page frame on entry. |
| `DataTable(parent, columns, *, key)` | Columns are `(record_field, heading, width)` tuples. Load row dictionaries with `set_rows(records)`. `selected_key()` returns a string or `None`. |
| `FormDialog(parent, title, fields, *, values=None, on_save=None, on_error=None)` | Fields are `(record_field, label)` tuples. Pass a save callable receiving a dictionary of input strings to enable editing. Omit it for a read-only view. |
| `StatusBar.show(message, *, error=False)` | Show English operation feedback. Pass `error=True` for failures. |

Continuous forms combine a labeled search or filter, a `DataTable` with headers and row selection, Add and Edit when allowed, and Refresh. View and Edit require selection. Forms represent a single record using Add, Edit or View as allowed by business rules. Required inputs have visible labels, save failures remain in the form, and Cancel closes without writing. A modal read-only dialog has Close. Use clear English validation messages and status feedback. High-risk actions stay disabled while rules are pending.

Name page classes `<Module>Page` and files `<module>_page.py`. User-facing navigation labels follow `MainWindow.pages`. Keep SQL and connector calls outside UI code. The shared form translates repository errors into visible messages. The Categories module demonstrates both form types. Additional field widgets can be proposed when later pages need them.
