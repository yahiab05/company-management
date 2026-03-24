from gui.gui_pyhon.settings_gui import SettingsGui  

from database.models import Settings
from database.database import SessionLocal

from PyQt6.QtWidgets import QMessageBox


class SettingsControl(SettingsGui):
    def __init__(self):
        super().__init__()

