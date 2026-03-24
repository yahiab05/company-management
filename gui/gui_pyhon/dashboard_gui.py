from os import path

from PyQt6.QtWidgets import QWidget, QGridLayout
from PyQt6.uic import loadUi

from database.models import Staff, Equipment, Vehicle, Notification
from database.database import SessionLocal
from .base_dashboard import BaseDashboard


class DashboardGui(QWidget):
    db = SessionLocal()
    def __init__(self):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_file = path.join(base_dir, "..", "ui", "dashboard.ui")

        loadUi(ui_file, self)

        self.lay = QGridLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.lay.setSpacing(0)
        self.setLayout(self.lay)

        info = Staff.get_dash_info(self.db)
        self.dash_staff = BaseDashboard("Staff Section", 0, info)

        info = Vehicle.get_dash_info(self.db)
        self.dash_vehicle = BaseDashboard("Vehicle Section", 0, info)

        info = Equipment.get_dash_info(self.db)
        self.dash_equipments = BaseDashboard("Equipment Section", 0, info)

        info = Notification.get_dash_info(self.db)
        self.dash_notification = BaseDashboard("Notification Section", 3, info)

        self.lay.addWidget(self.dash_staff, 0, 0)
        self.lay.addWidget(self.dash_vehicle, 0, 1)
        self.lay.addWidget(self.dash_equipments, 1, 0)
        self.lay.addWidget(self.dash_notification, 1, 1)