from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QFont

from os import path

from PyQt6.uic import loadUi

import gui.static.resources.dialog

from database.models import Notification
from database.database import SessionLocal


class BaseNotification(QWidget):
    db = SessionLocal()
    def __init__(self, title:str, message:str, id, bg=None, parent=None):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_path = path.join(base_dir, "..", "ui", "baseNotification.ui")
        loadUi(ui_path, self)

        font = QFont()
        font.setPointSize(16)  # Your desired size
        self.title.setFont(font)
        font.setPointSize(25)
        self.message.setFont(font)

        if bg:
            self.setStyleSheet("background-color: red;")

        self.title.setText(title)
        self.message.setText(message)

        self.id = id

        self.close_btn.clicked.connect(self.close_notification)

    def close_notification(self):
        self.close()

        Notification.delete(db=self.db, notif_id=self.id)

        