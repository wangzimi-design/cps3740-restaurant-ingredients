from ui.pages.pending_page import PendingPage


class SupplierCatalogPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented. This page will show ingredients offered by each supplier.',
                         actions=('Add', 'View', 'Edit', 'Refresh'),
                         columns=(('supplier_ingredient_id', 'ID', 70), ('supplier_name', 'Supplier', 170),
                                  ('ingredient_name', 'Ingredient', 165), ('quoted_unit_price', 'Unit Price (CNY)', 135)))
