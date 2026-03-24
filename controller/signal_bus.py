from PyQt6.QtCore import pyqtSignal, QObject, QThread

class SignalBus(QObject):
    contract_type_changed = pyqtSignal()
    post_changed = pyqtSignal()
    degree_changed = pyqtSignal()

    family_changed = pyqtSignal()
    state_changed = pyqtSignal()
    fournisseur_changed = pyqtSignal()

    linked_to_changed = pyqtSignal()

    staff_info = pyqtSignal()
    equipment_info = pyqtSignal()
    vehicle_info = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.signals_mapping = {
            "contract_type": self.contract_type_changed,
            "post": self.post_changed,
            "degree": self.degree_changed,
            "family": self.family_changed,
            "state": self.state_changed,
            "fournisseur": self.fournisseur_changed,
            "linked_to": self.linked_to_changed,
            "staff_info": self.staff_info,
            "equipment_info": self.equipment_info,
            "vehicle_info": self.vehicle_info
    }

    def get_signal(self, signal_name: str):
        return self.signals_mapping[signal_name]

signal = SignalBus()

class Worker(QThread):
    finished = pyqtSignal()

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        self.func(*self.args, **self.kwargs)
        self.finished.emit()

