from datetime import date
from os import path
from gui.gui_pyhon.popups.add_base import AddBase
from gui.gui_pyhon.popups.edit_base import EditBase
from database.models import Vehicle
from database.database import SessionLocal
from models.table import TableModel
from gui.gui_pyhon.popups.vehicle_data import VehicleData
from controller.file_manager_control import FileManagerControl
from models.outputing import PrintPreviewDemo, export_to_excel
from controller.signal_bus import signal

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QMessageBox

class VehicleManager:
    db = SessionLocal()

    def __init__(self):
        self.add_dialog = AddBase(VehicleData()) 
        self.edit_dialog = EditBase(VehicleData())

        self.header = ["ID", "Code", "Immatriculation", "N° de Serie", "Prix d'achat", "Prix de vente",
                       "En service", "Fin d'assurance", "Prix d'assurance", "Fin de Visite Tech",
                       "Prix de Visite Tech", "Fin de la Vignette", "Prix de la Vignette"]
        self.attr = ["id", "code", "plate_number", "series_number", "buy_price", "sell_price", 
                     "in_service", "end_insurance", "price_insurance", "end_visite_technique", 
                     "price_visite_technique", "end_vignette", "price_vignette"]
        
        self.identifier = None

    def load_data(self, filtered_data=None):
        if filtered_data is not None:
            data = filtered_data
        else:
            data = Vehicle.get_all(self.db)

        if hasattr(self, 'model'):
            self.model.update_data(data)
        else:
            self.model = TableModel(headers=self.header, data=data, attr=self.attr)


    def add_vehicle_dialog(self):
        try:
            self.add_dialog.validate_btn.clicked.disconnect()
        except TypeError:
            pass
        self.add_dialog.validate_btn.clicked.connect(lambda: self.vehicle_control(add=True))
        self.add_dialog.exec()

    def edit_vehicle_dialog(self):
        try:
            self.edit_dialog.validate_btn.clicked.disconnect()
        except TypeError:
            pass
        self.edit_dialog.validate_btn.clicked.connect(lambda: self.vehicle_control(add=False))
        self.edit_dialog.exec()

    def vehicle_control(self, add):
        if add:
            dialog = self.add_dialog
        else:
            dialog = self.edit_dialog

        code = dialog.content.code.text()
        plate_number = dialog.content.plate_number.text()
        series_number = dialog.content.series_number.text()
        buy_price = dialog.content.buy_price.value()
        sell_price = dialog.content.sell_price.value()
        in_service = dialog.content.in_service.isChecked()
        end_insurance = dialog.content.end_insurance.date().toPyDate()
        price_insurance = dialog.content.price_insurance.value()
        end_visite_technique = dialog.content.end_visite_technique.date().toPyDate()
        price_visite_technique = dialog.content.price_visite_technique.value()
        end_vignette = dialog.content.end_vignette.date().toPyDate()
        price_vignette = dialog.content.price_vignette.value()

        if code == "" or plate_number == "" or series_number == "" or buy_price == "" or sell_price == "":
            QMessageBox.critical(dialog, "Error", "Please fill all the fields")
            return
        if end_insurance == date(2000, 1, 1) or end_visite_technique == date(2000, 1, 1) or end_vignette == date(2000, 1, 1):
            QMessageBox.critical(dialog, "Error", "Please select a valid date")
            return
        if price_insurance == 0 or price_visite_technique == 0 or price_vignette == 0 or buy_price <= 0:
            QMessageBox.critical(dialog, "Error", "Please select a valid date")
            return

        if add:
            self.add_vehicle(code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette)
        else:
            self.edit_vehicle(code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette)
            
    def add_vehicle(self, code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette):
        try: 
            dossier = FileManagerControl.create_folder("vehicles", plate_number)
            Vehicle.create(self.db, code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette, dossier)
            QMessageBox.information(self.add_dialog, "Success", "Vehicle added successfully")
            self.add_dialog.close()
            self.load_data()
            self.clear()
        except Exception as e:
            QMessageBox.critical(self.add_dialog, "Error", str(e))
            self.db.rollback()
            FileManagerControl.delete_folder(dossier)
            return
        
    def edit_vehicle(self, code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette):
        if not self.identifier:
            QMessageBox.critical(self.edit_dialog, "Error", "Please select an row")
            return
        try:
            Vehicle.update(self.db, notif_id=self.identifier, code=code, plate_number=plate_number, series_number=series_number,
                buy_price=buy_price, sell_price=sell_price, in_service=in_service, end_insurance=end_insurance, 
                price_insurance=price_insurance, end_visite_technique=end_visite_technique, 
                price_visite_technique=price_visite_technique, end_vignette=end_vignette, 
                price_vignette=price_vignette)
            QMessageBox.information(self.edit_dialog, "Success", "Vehicle updated successfully")
            self.edit_dialog.close()
            self.load_data()
            self.identifier = None
        except Exception as e:
            QMessageBox.critical(self.edit_dialog, "Error", str(e))
            self.db.rollback()
            return

    def del_security(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText("Are you sure you want to delete this Item?")
        msg.setWindowTitle("Delete Staff")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.button(QMessageBox.StandardButton.Yes).clicked.connect(lambda: self.delete_vehicle())
        msg.exec()

    def delete_vehicle(self):
        try:
            dossier = Vehicle.get_dossier(self.db, id=self.identifier)
            Vehicle.delete(self.db, notif_id=self.identifier)
            QMessageBox.information(self.add_dialog, "Success", "Vehicle deleted successfully")
            self.load_data()
            self.identifier = None
            FileManagerControl.delete_file(dossier)
        except Exception as e:
            QMessageBox.critical(self.add_dialog, "Error", str(e))
            self.db.rollback()
            return
        
    def open_folder(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        dossier = Vehicle.get_dossier(self.db, id=self.identifier)
        if not path.exists(dossier):
            QMessageBox.critical(self.add_dialog, "Error", "The folder does not exist")
            return
        self.folder = FileManagerControl(folder_path=dossier)
        self.folder.exec()
        
    def fill_edit_dialog(self, code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette):
        self.edit_dialog.content.code.setText(code)
        self.edit_dialog.content.plate_number.setText(plate_number)
        self.edit_dialog.content.series_number.setText(series_number)
        self.edit_dialog.content.buy_price.setValue(buy_price)
        self.edit_dialog.content.sell_price.setValue(sell_price)
        self.edit_dialog.content.in_service.setChecked(in_service)
        self.edit_dialog.content.end_insurance.setDate(end_insurance)
        self.edit_dialog.content.price_insurance.setValue(price_insurance)
        self.edit_dialog.content.end_visite_technique.setDate(end_visite_technique)
        self.edit_dialog.content.price_visite_technique.setValue(price_visite_technique)
        self.edit_dialog.content.end_vignette.setDate(end_vignette)
        self.edit_dialog.content.price_vignette.setValue(price_vignette)

    def clear(self):
        self.add_dialog.content.code.clear()
        self.add_dialog.content.plate_number.clear()
        self.add_dialog.content.series_number.clear()
        self.add_dialog.content.buy_price.setValue(0)
        self.add_dialog.content.sell_price.setValue(0)
        self.add_dialog.content.in_service.setChecked(True)
        self.add_dialog.content.end_insurance.setDate(QDate(2000, 1, 1))
        self.add_dialog.content.price_insurance.setValue(0)
        self.add_dialog.content.end_visite_technique.setDate(QDate(2000, 1, 1))
        self.add_dialog.content.price_visite_technique.setValue(0)
        self.add_dialog.content.end_vignette.setDate(QDate(2000, 1, 1))
        self.add_dialog.content.price_vignette.setValue(0)

    def filter_data(self, plate_number: str=None, buy_price: float=None, buy_price_op: str=None,
                      sell_price: float=None, sell_price_op: str=None,
                      insurance_date: date=None, visite_technique_date: date=None, vignette_date: date=None,
                      in_service: bool=None):
        data = Vehicle.get_by_filter(db = self.db, plate_number=plate_number, buy_price=buy_price, buy_price_op=buy_price_op, 
            insurance_date=insurance_date, visite_technique_date=visite_technique_date, vignette_date=vignette_date, 
            in_service=in_service, sell_price=sell_price, sell_price_op=sell_price_op)
        
        self.load_data(data)

    def print_tabel(self):
        header = ["Immatriculation", "En service", "Fin d'assurance", "Fin de Visite Tech",
                        "Fin de la Vignette"]
        attr = ["plate_number", "in_service", "end_insurance", "end_visite_technique",
                     "end_vignette"]
        data = self.model.get_data()
        prepared_data = [item.to_row(attr) for item in data]
        printer = PrintPreviewDemo(title="List de Vehicule", header=header, data=prepared_data)
        printer.show_preview()

    def excel_table(self):
        data = self.model.get_data()
        prepared_data = [item.to_row(self.attr) for item in data]
        export_to_excel(parent=self.base, headers= self.header, data = prepared_data)
        
    