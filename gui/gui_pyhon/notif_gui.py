from os import path

from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.uic import loadUi


class NotificationGui(QWidget):
    def __init__(self):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_file = path.join(base_dir, "..", "ui", "notification.ui")

        loadUi(ui_file, self)

        self.container = QWidget()
        self.lay = QVBoxLayout(self.container)  # ✅ attach layout to container, not self
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)
        self.lay.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.notif_area.setWidget(self.container)
        self.notif_area.setWidgetResizable(True)
