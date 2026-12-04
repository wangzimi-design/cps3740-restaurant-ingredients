from ui.pages.pending_page import PendingPage


class ReportsPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented. Inventory and procurement reports will be available here.',
                         actions=('Inventory Report', 'Procurement Report'))
