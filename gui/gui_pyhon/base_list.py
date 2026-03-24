from PyQt6.QtWidgets import QWidget, QMessageBox
from PyQt6.uic import loadUi

from os import path

import gui.static.resources.dialog

from database.models import Settings, Staff, Equipment
from database.database import SessionLocal
from controller.signal_bus import signal

class BaseList(QWidget):
    db = SessionLocal()
    def __init__(self, title, col):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_path = path.join(base_dir, "..", "ui", "listing.ui")

        loadUi(ui_path, self)

        self.title.setText(title)
        self.col = col
        self.show_list()
        self.signal = signal.get_signal(col)

        self.add_btn.clicked.connect(self.add)
        self.delete_btn.clicked.connect(self.delete_security)
        self.entry.textChanged.connect(self.show_list)

    def add(self):
        name = self.entry.text()
        if not name:
            return
        
        try:
            Settings.add(db=self.db, column_name=self.col, value=name)
            self.list.addItem(name)
            self.entry.clear()
            self.signal.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def delete_security(self):
        if self.is_used():
            QMessageBox.critical(self, "", "Cet item est en cours d'utilisation. Vous ne pouvez pas le supprimer")
            return
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setText("Are you sure you want to delete this item?")
        msg.setWindowTitle("Delete")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            self.delete()

    def delete(self):
        item = self.list.currentItem().text()
        if not item:
            return
        try:
            Settings.delete(db=self.db, column_name=self.col, value=item)
            self.list.takeItem(self.list.currentRow())
            self.signal.emit()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def show_list(self):
        items = Settings.get_columns(db=self.db, column_name=self.col, search_word=self.entry.text())
        self.list.clear()
        for item in items:
            self.list.addItem(item)

    def is_used(self):
        item = self.list.currentItem().text()
        result = (Staff.can_delete_setting(db=self.db, column_name=self.col, value=item) or
                  Equipment.can_delete_setting(db=self.db, column_name=self.col, value=item))
        return result
