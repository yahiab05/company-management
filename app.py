from os import path
from sys import argv, exit

from PyQt6.QtWidgets import QApplication
from controller.main_control import MainControl
from models.settings.translation.utils import get_language

from PyQt6.QtCore import QTranslator

def setup_translation():
    language = get_language()
    translator = QTranslator()

    file_name = path.join(path.abspath(path.dirname(__file__)), "models", 
                             "settings", "translation", f"translations_{language}.qm")
    if translator.load(file_name):

        app.installTranslator(translator)

    else:
        pass
if __name__ == "__main__":
    app = QApplication(argv)

    setup_translation()

    base_dir = path.dirname(path.abspath(__file__))
    ui_path = path.join(base_dir, "gui", "ui", "mainWindow.ui")
    window = MainControl(ui_path)
    window.show()

    exit(app.exec())