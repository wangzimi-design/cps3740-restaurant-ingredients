import tkinter as tk

from config.settings import ConfigurationError, Settings
from database.connection import Database
from repositories.category_repository import CategoryRepository
from ui.main_window import MainWindow


def create_application(root, category_repository=None):
    configuration_error = ''
    if category_repository is None:
        try:
            category_repository = CategoryRepository(Database(Settings.load()))
        except ConfigurationError as error:
            configuration_error = str(error)
    return MainWindow(root, category_repository, configuration_error)


def main():
    root = tk.Tk()
    create_application(root)
    root.mainloop()


if __name__ == '__main__':
    main()
