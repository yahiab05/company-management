from os import path
from PyQt6.QtWidgets import QWidget, QHeaderView
from PyQt6.uic import loadUi

import gui.static.resources.template

class BaseWidget(QWidget):
    def __init__(self, title: str, with_total: bool = True, parent=None):
        super().__init__(parent)

        base_dir = path.dirname(path.abspath(__file__))
        ui_path = path.join(base_dir, "..", "ui", "baseWidget.ui")
        
        loadUi(ui_path, self)

        self.page_title = title
        self.with_total = with_total
        self.table.resizeColumnsToContents()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.model = self.get_table_model()

        self.filter_frame.setHidden(True)

        self.filter_btn.clicked.connect(lambda: self.filter_frame.setHidden(not self.filter_frame.isHidden()))
        self.setup()

    def setup(self):
        self.title.setText(self.page_title)
        if not self.with_total:
            self.total.hide()
            self.total_label.hide()

    def get_table_model(self):
        return None