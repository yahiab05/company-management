from PyQt6.QtWidgets import QWidget, QTableWidgetItem, QHeaderView
from PyQt6.uic import loadUi

from os import path

from database.database import SessionLocal
from controller.signal_bus import Worker

class BaseDashboard(QWidget):
    db = SessionLocal()
    def __init__(self, title:str, id:int, info):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_file = path.join(base_dir, "..", "ui", "baseDashboard.ui")

        loadUi(ui_file, self)

        self.title.setText(title)
        self.identifier = id
        self.info = info

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.fill_widget()

    def clear_table(self):
        self.table.setRowCount(0)

    def fill_widget(self):
        if self.identifier == 0:
            self.fill()
        elif self.identifier == 3:
            self.fill_notification()

    def fill(self):
        self.table.setRowCount(len(self.info))
        self.table.setColumnCount(2)

        for row, (key, value) in enumerate(self.info.items()):
            self.table.setItem(row, 0, QTableWidgetItem(str(key)))
            if value is None:
                self.table.setItem(row, 1, QTableWidgetItem(""))
                continue
            self.table.setItem(row, 1, QTableWidgetItem(str(value)))

    def fill_notification(self):
        self.table.setRowCount(len(self.info))
        self.table.setColumnCount(2)

        for row, notif in enumerate(self.info):
            self.table.setItem(row, 0, QTableWidgetItem(str(notif.title)))
            self.table.setItem(row, 1, QTableWidgetItem(str(notif.message)))