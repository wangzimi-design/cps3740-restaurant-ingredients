from ui.pages.pending_page import PendingPage


class QueriesPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented in the application. The first operator queries are available '
                                         'in database/queries/operators.sql for MySQL Workbench.', actions=('Run Query',))
