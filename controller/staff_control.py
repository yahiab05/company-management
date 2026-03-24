from controller.signal_bus import signal
from gui.gui_pyhon.staff_gui import StaffGui
from models.managers.staff_manager import StaffManager

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QMessageBox


class StaffControl(StaffGui, StaffManager):
    def __init__(self):
        super().__init__()

        self.base.add_btn.clicked.connect(self.add_to_staff)
        self.base.edit_btn.clicked.connect(self.on_edit_clicked)
        self.base.table.clicked.connect(self.select)
        self.base.delete_btn.clicked.connect(self.del_security)
        self.base.folder_btn.clicked.connect(self.open_folder)

        self.base.search_btn.clicked.connect(self.filter_funtion)
        self.base.reset_btn.clicked.connect(self.reset_filter)

        self.base.print_btn.clicked.connect(self.print_table)
        self.base.excel_btn.clicked.connect(self.excel_table)

        self.row = None

        self.load_data()
        self.show_info()

        self.model.modelReset.connect(self.show_info)

        self.base.table.setModel(self.model)
        self.base.table.setColumnHidden(0, True)

    def on_edit_clicked(self):
        try:
            self.get_data()
            self.edit_the_staff()
        except TypeError:
            QMessageBox.critical(self, "Erreur", "Veuillez choisir un ligne d'abord")

    def show_info(self):
        self.base.nb_line.setText(str(len(self.model.get_data())))
        total = self.model.sum_column("salary")
        self.base.total.setText(str(total))

    def select(self):
        index = self.base.table.currentIndex()
        if index.isValid():
            self.row = index.row()
            self.identifier = self.model.get_data()[self.row].id

    def open_edit_dialog(self):
        if self.identifier:
            self.edit_the_staff()
        else:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            

    def get_data(self):
        matricule = self.model.get_data()[self.row].matricule
        name = self.model.get_data()[self.row].name
        salary = float(self.model.get_data()[self.row].salary)
        debute = QDate(self.model.get_data()[self.row].debute)
        ending = QDate(self.model.get_data()[self.row].ending)
        contract_type = self.model.get_data()[self.row].contract_type
        post = self.model.get_data()[self.row].post
        certificate = self.model.get_data()[self.row].degree
        contract_ending = QDate(self.model.get_data()[self.row].contract_ending)
        is_active = self.model.get_data()[self.row].is_active

        self.fill_dialog(matricule, name, salary, debute, ending, contract_type, post, 
                         certificate, contract_ending, is_active)
        
    def filter_funtion(self):
        op_mapping = {"=": "eq", ">": "gt", "<": "lt", ">=": "gte", "<=": "lte", "!=": "ne"}


        name = self.base.search_name.text()
        name = name if name else None

        op_salary = self.filter.op.currentText()
        op_salary = op_mapping[op_salary] if op_salary else None
        salary = self.filter.salary.value()
        salary = salary if salary != 0 and op_salary else None

        op_anciennete = self.filter.op_2.currentText()
        op_anciennete = op_mapping[op_anciennete] if op_anciennete else None
        anciennete = self.filter.anciennete.value()
        anciennete = anciennete if anciennete != 0 and op_anciennete else None

        contract_type = self.filter.contract_type.currentText()
        contract_type = contract_type if contract_type else None

        post = self.filter.post.currentText()
        post = post if post else None

        degree = self.filter.study_level.currentText()
        degree = degree if degree else None

        is_active = self.filter.is_active.isChecked()

        self.filter_data(name=name, salary=salary, salary_op=op_salary, anciennete=anciennete, 
                         anciennete_op=op_anciennete, contract_type=contract_type, post=post, degree=degree, 
                         is_active=is_active)

    def reset_filter(self):
        self.base.search_name.clear()
        self.filter.salary.setValue(0)
        self.filter.contract_type.setCurrentIndex(-1)
        self.filter.post.setCurrentIndex(-1)
        self.filter.study_level.setCurrentIndex(-1)
        self.filter.is_active.setChecked(True)

        self.filter.op.setCurrentIndex(0)
        self.filter.op_2.setCurrentIndex(0)

        self.load_data()