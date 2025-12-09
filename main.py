import sys
from PyQt6.QtWidgets import QApplication
from controller.controller_principale import ControllerPrincipale
from view.main_window import MainWindow

def main():
    app = QApplication(sys.argv)

    controller_principale = ControllerPrincipale()
    window = MainWindow(controller_principale)
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
