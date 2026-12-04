from ui.pages.pending_page import PendingPage


class PurchasesPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented. Use this page to record completed receipts in a later phase. '
                                         'Amendments and cancellations are pending business rule review.',
                         actions=('Record Receipt', 'View', 'Refresh'),
                         columns=(('purchase_reference', 'Purchase Reference', 150), ('purchase_date', 'Date', 95),
                                  ('ingredient_name', 'Ingredient', 140), ('purchased_quantity', 'Quantity', 100),
                                  ('actual_unit_price', 'Unit Price (CNY)', 135)))
