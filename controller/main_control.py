from gui.gui_pyhon.main_gui import MainUi

from .dashboard_control import DashboardControl
from .equipment_control import EquipmentControl
from .staff_control import StaffControl
from .vehicle_control import VehicleControl
from .notif_control import NotificationControl
from .settings_control import SettingsControl
from .signal_bus import signal

class MainControl(MainUi):
    def __init__(self, ui_file):
        super().__init__(ui_file)

        self.d = DashboardControl()
        self.e = EquipmentControl()
        self.s = StaffControl()
        self.v = VehicleControl()
        self.n = NotificationControl()
        self.sett = SettingsControl()

        self.content.addWidget(self.d)
        self.content.addWidget(self.s)
        self.content.addWidget(self.e)
        self.content.addWidget(self.v)
        self.content.addWidget(self.n)
        self.content.addWidget(self.sett)

        self.dashboard_icon.clicked.connect(self.go_to_dashboard)
        self.staff_icon.clicked.connect(self.go_to_staff)
        self.equipment_icon.clicked.connect(self.go_to_equipments)
        self.cars_icon.clicked.connect(self.go_to_vehicle)
        self.notif_icon.clicked.connect(self.go_to_notification)
        self.settings_icon.clicked.connect(self.go_to_settings)

        self.dashboard_text.clicked.connect(self.go_to_dashboard)
        self.staff_text.clicked.connect(self.go_to_staff)
        self.equipment_text.clicked.connect(self.go_to_equipments)
        self.cars_text.clicked.connect(self.go_to_vehicle)
        self.notif_text.clicked.connect(self.go_to_notification)
        self.settings_text.clicked.connect(self.go_to_settings)

    def go_to_dashboard(self):
        self.content.setCurrentWidget(self.d)

    def go_to_staff(self):
        self.content.setCurrentWidget(self.s)
        signal.get_signal("contract_type").emit()
        signal.get_signal("post").emit()
        signal.get_signal("degree").emit()

    def go_to_equipments(self):
        self.content.setCurrentWidget(self.e)
        signal.get_signal("family").emit()
        signal.get_signal("state").emit()
        signal.get_signal("fournisseur").emit()
        signal.get_signal("linked_to").emit()

    def go_to_vehicle(self):
        self.content.setCurrentWidget(self.v)

    def go_to_notification(self):
        self.content.setCurrentWidget(self.n)

    def go_to_settings(self):
        self.content.setCurrentWidget(self.sett)