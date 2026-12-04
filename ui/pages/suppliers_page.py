from ui.pages.pending_page import PendingPage


class SuppliersPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented. This page will manage suppliers and contact details.',
                         actions=('Add', 'View', 'Edit', 'Refresh'),
                         columns=(('supplier_id', 'ID', 70), ('supplier_name', 'Supplier', 170),
                                  ('contact_person', 'Contact', 120), ('phone', 'Phone', 105),
                                  ('email', 'Email', 155)))
