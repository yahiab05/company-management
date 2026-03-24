from os import path

from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.uic import loadUi

from gui.gui_pyhon.popups.equipment_data import EquipmentData

from .base import BaseWidget
from .filters.staff_filter import StaffFilter


class StaffGui(QWidget):
    def __init__(self):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_file = path.join(base_dir, "..", "ui", "staff.ui")

        loadUi(ui_file, self)

        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.frame.setLayout(layout)

        self.base = BaseWidget("Staff Section")
        layout.addWidget(self.base)

        l = QVBoxLayout(self)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(0)
        self.base.filter_content.setLayout(l)

        self.filter = StaffFilter()
        l.addWidget(self.filter)