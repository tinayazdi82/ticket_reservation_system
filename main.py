from PyQt5.QtWidgets import QApplication
from gui.main_window import MainWindow
from database.db_setup import initialize_database

if __name__ == "__main__":
    app = QApplication([])
    initialize_database()
    window = MainWindow()
    window.show()
    app.exec_()