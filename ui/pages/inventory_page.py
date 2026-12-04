from ui.pages.pending_page import PendingPage


class InventoryPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented. This page will show stock by batch. '
                                         'Consumption and write-offs are pending business rule review.',
                         actions=('View', 'Refresh'),
                         columns=(('batch_id', 'Batch ID', 75), ('ingredient_name', 'Ingredient', 170),
                                  ('remaining_quantity', 'Remaining Quantity', 145), ('expiry_date', 'Expiry Date', 112)))
