from matplotlib.pyplot import title

from controller.signal_bus import signal
from gui.gui_pyhon.popups.add_base import AddBase
from gui.gui_pyhon.popups.edit_base import EditBase
from gui.gui_pyhon.popups.equipment_data import EquipmentData
from database.models import Equipment
from database.database import SessionLocal
from models.table import TableModel
from models.outputing import PrintPreviewDemo, export_to_excel

from PyQt6.QtWidgets import QMessageBox

class EquipmentManager:
    db = SessionLocal()

    def __init__(self) -> None:
        self.add_dialog = AddBase(EquipmentData())
        self.edit_dialog = EditBase(EquipmentData())

        self.header = ["ID", "Stock Code", "Nom", "Famille", "Prix", "Etat",
                       "Fournisseur", "Staff lié", "Date d'aquisition"]
        self.attr = ["id", "storage_code", "name", "family", "price", "state", 
                     "fournisseur", "linked_to", "date_aquisition"]
        self.identifier = None

    def add_equipment_dialog(self):
        try:
            self.add_dialog.validate_btn.clicked.disconnect()
        except TypeError:
            pass
        self.add_dialog.validate_btn.clicked.connect(lambda: self.equipment_control(add=True))
        self.add_dialog.exec()
        
    def edit_equipment_dialog(self):
        try:
            self.edit_dialog.validate_btn.clicked.disconnect()
        except TypeError:
            pass
        self.edit_dialog.validate_btn.clicked.connect(lambda: self.equipment_control(add=False))
        self.edit_dialog.exec()

    def del_security(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText("Are you sure you want to delete this Item?")
        msg.setWindowTitle("Delete Staff")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.button(QMessageBox.StandardButton.Yes).clicked.connect(lambda: self.delete_equipment())
        msg.exec()

    def delete_equipment(self):
        if self.identifier:
            Equipment.delete(self.db, self.identifier)
            self.load_data()
            self.identifier = None
        else:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
   
    def load_data(self, filter=None):
        if filter is not None:
            data = filter
        else:
            data = Equipment.get_all(self.db)
        if hasattr(self, 'model'):
            self.model.update_data(data)
        else:
            self.model = TableModel(headers=self.header, data=data, attr=self.attr)

    def filter_data(self, name: str = None, price: float = None, price_op: str = '=', 
                      family: str = None, fournisseur: str = None, 
                      state: str = None, linked_to: str = None):
        data = Equipment.get_by_filter(db=self.db, name=name, price=price, price_op=price_op, family=family, fournisseur=fournisseur, state=state, linked_to=linked_to)
        self.load_data(data)


    def equipment_control(self, add=True):
        if add:
            dialog = self.add_dialog
        else:
            dialog = self.edit_dialog

        storage_code = dialog.content.storage_code.text()
        name = dialog.content.name.text()
        family = dialog.content.family.currentText()
        price = dialog.content.price.value()
        state = dialog.content.state.currentText()
        fournisseur = dialog.content.fournisseur.currentText()
        linked_to = dialog.content.linked_to.currentText()

        if storage_code == "" or name == "" or family == "" or price == "" or state == "" or fournisseur == "" or linked_to == "":
            QMessageBox.critical(dialog, "Error", "Please fill all the fields")
            return

        if add:
            self.add_equipment(storage_code, name, family, price, state, fournisseur, linked_to)
        else:
            self.edit_equipment(storage_code, name, family, price, state, fournisseur, linked_to)

    def add_equipment(self, storage_code, name, family, price, state, fournisseur, linked_to):
        try:
            Equipment.create(self.db, storage_code, name, family, price, state, fournisseur, linked_to)
            QMessageBox.information(self.add_dialog, "Success", "Equipment added successfully")
            self.add_dialog.close()
            self.load_data()
            self.clear()    
        except Exception as e:
            QMessageBox.critical(self.add_dialog, "Error", str(e))
            self.db.rollback()
            return
        
    def edit_equipment(self, storage_code, name, family, price, state, fournisseur, linked_to):
        try:
            Equipment.update(self.db, notif_id=self.identifier, storage_code=storage_code, name=name, 
                             family=family, price=price, state=state, fournisseur=fournisseur, 
                             linked_to=linked_to)
            self.load_data()
            QMessageBox.information(self.edit_dialog, "Success", "Equipment updated successfully")
            self.edit_dialog.close()
            self.identifier = None
        except Exception as e:
            QMessageBox.critical(self.edit_dialog, "Error", str(e))
            self.db.rollback()
            return
        
    def fill_edit_dialog(self, storage_code, name, family, price, state, fournisseur, linked_to):
        self.edit_dialog.content.storage_code.setText(storage_code)
        self.edit_dialog.content.name.setText(name)
        self.edit_dialog.content.family.setCurrentText(family)
        self.edit_dialog.content.price.setValue(price)
        self.edit_dialog.content.state.setCurrentText(state)
        self.edit_dialog.content.fournisseur.setCurrentText(fournisseur)
        self.edit_dialog.content.linked_to.setCurrentText(linked_to)

    def clear(self):
        self.add_dialog.content.storage_code.clear()
        self.add_dialog.content.name.clear()
        self.add_dialog.content.family.setCurrentIndex(-1)
        self.add_dialog.content.price.setValue(0)
        self.add_dialog.content.state.setCurrentIndex(0)
        self.add_dialog.content.fournisseur.setCurrentIndex(-1)
        self.add_dialog.content.linked_to.setCurrentIndex(-1)

    def print_table(self):
        data = self.model.get_data()
        prepare_data = [[item.storage_code, item.name, item.price, item.linked_to, item.fournisseur] for item in data]
        prepare_header = ["Stock Code", "Nom", "Prix", "Lie a", "Fournisseur"]
        printer = PrintPreviewDemo(title= "Liste d'Equipement", header= prepare_header, data= prepare_data)
        printer.show_preview()

    def excel_table(self):
        header = ["ID", "Stock Code", "Nom", "Famille", "Prix", "Etat",
                       "Fournisseur", "Date d'aquisition", "Staff lié"]
        export_to_excel(self.base, header, data=self.model.get_data())

