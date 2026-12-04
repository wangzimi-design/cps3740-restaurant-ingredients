from ui.pages.pending_page import PendingPage


class IngredientsPage(PendingPage):
    def __init__(self, parent):
        super().__init__(parent, message='Not implemented. Ingredient records and reorder levels will appear here.',
                         actions=('Add', 'View', 'Edit', 'Refresh'),
                         columns=(('ingredient_id', 'ID', 70), ('ingredient_name', 'Ingredient', 180),
                                  ('category', 'Category', 130), ('unit', 'Unit', 70),
                                  ('reorder_level', 'Reorder Level', 110)))
