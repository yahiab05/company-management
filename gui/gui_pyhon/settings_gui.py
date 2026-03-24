from PyQt6.QtWidgets import QWidget, QHBoxLayout
from PyQt6.uic import loadUi

from os import path

from .base_list import BaseList


class SettingsGui(QWidget):
    def __init__(self):
        super().__init__()

        base_dir = path.dirname(path.abspath(__file__))
        ui_path = path.join(base_dir, "..", "ui", "settings.ui")

        loadUi(ui_path, self)

        self.contract_type = BaseList("Type de Contrat", "contract_type")
        self.post = BaseList("Post", "post")
        self.degree = BaseList("Niveau d'étude", "degree")

        staff_layout = QHBoxLayout(self.staff_frame)
        staff_layout.setContentsMargins(1, 0, 0, 0)
        staff_layout.setSpacing(10)

        staff_layout.addWidget(self.contract_type)
        staff_layout.addWidget(self.post)
        staff_layout.addWidget(self.degree)


        self.family = BaseList("Famille", "family")
        self.state = BaseList("Etat", "state")
        self.fournisseur = BaseList("Fournisseur", "fournisseur")

        equipment_layout = QHBoxLayout(self.equipment_frame)
        equipment_layout.setContentsMargins(1, 0, 0, 0)
        equipment_layout.setSpacing(10)

        equipment_layout.addWidget(self.family)
        equipment_layout.addWidget(self.state)
        equipment_layout.addWidget(self.fournisseur)