from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from os import path

from controller.signal_bus import signal
from gui.gui_pyhon.popups.add_base import AddBase
from gui.gui_pyhon.popups.edit_base import EditBase
from database.models import Staff
from database.database import SessionLocal
from models.table import TableModel

from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import QDate
from gui.gui_pyhon.popups.staff_data import StaffData

from controller.file_manager_control import FileManagerControl
from models.outputing import PrintPreviewDemo, export_to_excel

class StaffManager:
    db = SessionLocal()

    def __init__(self):
        self.add_dialog = AddBase(StaffData())
        self.edit_dialog = EditBase(StaffData())

        self.header = ["ID", "Matricule", "Nom", "Salaire", "Debut", "Fin", "Anciennete", "Type de Contrat",
                  "Post", "Niveau d'étude", "Fin du Contrat", "Active"]
        
        self.attr = ["id", "matricule", "name", "salary", "debute", "ending", "anciennete",
                     "contract_type", "post", "degree", "contract_ending", "is_active"]
        
        self.identifier = None

    def load_data(self, filtered_data=None):
        if filtered_data is not None:
            data = filtered_data
        else:
            data = Staff.get_all(self.db)

        if hasattr(self, 'model'):
            self.model.update_data(data)
        else:
            self.model = TableModel(headers=self.header, data=data, attr=self.attr)

    def filter_data(self,
        name: str = None,
        salary: float = None,
        salary_op: str = None,
        anciennete: int = None,
        anciennete_op: str = None,
        contract_type: str = None,
        post: str = None,
        degree: str = None,
        is_active: bool = None
                    ):
        
        data = Staff.get_by_filter(db=self.db, name=name, salary=salary, 
                                   salary_op=salary_op, anciennete=anciennete, 
                                   anciennete_op=anciennete_op, contract_type=contract_type, 
                                   post=post, degree=degree, is_active=is_active)
        self.load_data(data)
        

    def add_to_staff(self):
        try:
            self.add_dialog.validate_btn.clicked.disconnect()
        except TypeError:
            pass
        self.add_dialog.validate_btn.clicked.connect(lambda:self.staff_control())
        self.add_dialog.exec()
        
    def edit_the_staff(self):
        try:
            self.edit_dialog.validate_btn.clicked.disconnect()
        except TypeError:
            pass
        self.edit_dialog.validate_btn.clicked.connect(lambda: self.staff_control(add=False))
        self.edit_dialog.exec()
        
    def open_folder(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        dossier = Staff.get_dossier(self.db, id=self.identifier)
        if not path.exists(dossier):
            QMessageBox.critical(self.add_dialog, "Error", "The folder does not exist")
            return
        self.folder = FileManagerControl(folder_path=dossier)
        self.folder.exec()

    def del_security(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText("Are you sure you want to delete this Item?")
        msg.setWindowTitle("Delete Staff")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.button(QMessageBox.StandardButton.Yes).clicked.connect(lambda: self.delete_staff())
        msg.exec()

    def delete_staff(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        try:
            dossier = Staff.get_dossier(self.db, id=self.identifier)
            Staff.delete(self.db, notif_id=self.identifier)
            QMessageBox.information(self.add_dialog, "Success", "Staff deleted successfully")
            self.load_data()
            self.identifier = None
            FileManagerControl.delete_file(dossier)
        except Exception as e:    
            QMessageBox.critical(self.add_dialog, "Error", str(e))
            self.db.rollback()

    def staff_control(self, add=True):
        if add:
            dialog = self.add_dialog
        else:
            dialog = self.edit_dialog

        matricule = dialog.content.matricule.text()
        name = dialog.content.name.text()
        salary = dialog.content.salary.value()
        debute = dialog.content.debute_date.date().toPyDate()
        ending = dialog.content.ending_date.date().toPyDate()
        contract_type = dialog.content.contract_type.currentText()
        post = dialog.content.post.currentText()
        certificate = dialog.content.study_level.currentText()
        contract_ending = dialog.content.end_contract.date().toPyDate()
        is_active = dialog.content.is_active.isChecked()

        if matricule == "" or name == "" or salary == 0 or contract_type == "" or post == "" or certificate == "":
            QMessageBox.critical(dialog, "Error", "Veuiller remplir tout les informations!")
            return
        if debute == date(2000, 1, 1) or contract_ending == date(2000, 1, 1):
            QMessageBox.critical(dialog, "Error", "selectioner une date valide!")
            return

        ending = ending if ending != date(2000, 1, 1) else None

        if add:
            self.add_staff(matricule, name, salary, debute, ending, contract_type, post, certificate, 
                        contract_ending, is_active)
        else:
            self.edit_staff(matricule, name, salary, debute, ending, contract_type, post, certificate, 
                        contract_ending, is_active)

    def add_staff(self, matricule, name, salary, debute, ending, contract_type, post, certificate, 
                  contract_ending, is_active):
        if ending:
            anciente = relativedelta(ending, debute).years
        else:
            anciente = relativedelta(datetime.now(), debute).years

        if anciente < 0:
            QMessageBox.critical(self.add_dialog, "Error", "The employee's contract cannot be ended before it started")
            return
        try:
            dossier = FileManagerControl.create_folder("staff", matricule)
            Staff.create(self.db, matricule=matricule, name=name, salary=salary, debute=debute, ending=ending, 
                        contract_type=contract_type, post=post, degree=certificate, contract_ending=contract_ending, 
                        is_active=is_active, dossier=dossier, anciennete=anciente)
            QMessageBox.information(self.add_dialog, "Success", "Staff added successfully")
            self.add_dialog.close()
            self.load_data()
            self.clear()
        except Exception as e:
            QMessageBox.critical(self.add_dialog, "Error", str(e))
            self.db.rollback()
            FileManagerControl.delete_file(dossier)
            return
        
        self.load_data()

    def edit_staff(self, matricule, name, salary, debute, ending, contract_type, post, certificate, 
                   contract_ending, is_active):
        if ending:
            anciente = relativedelta(ending, debute).years
        else:
            anciente = relativedelta(datetime.now(), debute).years

        try:
            if not self.identifier:
                QMessageBox.critical(self.edit_dialog, "Error", "Selectioner une ligne SVP!")
                return
            Staff.update(self.db, notif_id=self.identifier, matricule=matricule, name=name, salary=salary, debute=debute, ending=ending,
                         contract_type=contract_type, post=post, degree=certificate, contract_ending=contract_ending,
                         is_active=is_active, dossier="", anciennete=anciente)
            QMessageBox.information(self.edit_dialog, "Success", "Staff updated successfully")
            self.edit_dialog.close()
            self.identifier = None
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self.edit_dialog, "Error", str(e))
            self.db.rollback()
            return

    def fill_dialog(self, matricule, name, salary, debute, ending, contract_type, post, 
                    certificate, contract_ending, is_active):
        self.edit_dialog.content.matricule.setText(matricule)
        self.edit_dialog.content.name.setText(name)
        self.edit_dialog.content.salary.setValue(salary)
        self.edit_dialog.content.debute_date.setDate(debute)
        self.edit_dialog.content.ending_date.setDate(ending)
        self.edit_dialog.content.contract_type.setCurrentText(contract_type)
        self.edit_dialog.content.post.setCurrentText(post)
        self.edit_dialog.content.study_level.setCurrentText(certificate)
        self.edit_dialog.content.end_contract.setDate(contract_ending)
        self.edit_dialog.content.is_active.setChecked(is_active)

    def clear(self):
        self.add_dialog.content.matricule.clear()
        self.add_dialog.content.name.clear()
        self.add_dialog.content.salary.setValue(0)
        self.add_dialog.content.debute_date.setDate(QDate(2000, 1, 1))
        self.add_dialog.content.ending_date.setDate(QDate(2000, 1, 1))
        self.add_dialog.content.contract_type.setCurrentIndex(-1)
        self.add_dialog.content.post.setCurrentIndex(-1)
        self.add_dialog.content.study_level.setCurrentIndex(-1)
        self.add_dialog.content.end_contract.setDate(QDate(2000, 1, 1))
        self.add_dialog.content.is_active.setChecked(True)

    def print_table(self):
        header = ["Nom", "Salaire", "Post",
                  "Niveau d'étude", "Fin du Contrat"]
        attr =["name", "salary", "post", "degree",
               "contract_ending"]

        data = self.model.get_data()
        prepared_data = [item.to_row(attr) for item in data]
        printer = PrintPreviewDemo(title="List des employés", header=header, data=prepared_data)
        printer.show_preview()

    def excel_table(self):
        data = self.model.get_data()
        prepared_data = [item.to_row(self.attr) for item in data]
        export_to_excel(parent=self.base, headers=self.header, data=prepared_data)

