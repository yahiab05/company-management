from gui.gui_pyhon.vehicle_gui import VehicleGui
from models.managers.vehicle_manager import VehicleManager

from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import QDate

from datetime import date


class VehicleControl(VehicleGui, VehicleManager):
    def __init__(self):
        super().__init__()

        self.base.add_btn.clicked.connect(self.add_vehicle_dialog)
        self.base.edit_btn.clicked.connect(self.on_edit_clicked)
        self.base.table.clicked.connect(self.select)
        self.base.delete_btn.clicked.connect(self.del_security)
        self.base.folder_btn.clicked.connect(self.open_folder)
        self.base.search_btn.clicked.connect(self.filter_function)
        self.base.reset_btn.clicked.connect(self.reset_filter)

        self.base.print_btn.clicked.connect(self.print_tabel)
        self.base.excel_btn.clicked.connect(self.excel_table)

        self.row = None

        self.load_data()
        self.show_info()

        self.model.modelReset.connect(self.show_info)

        self.base.table.setModel(self.model)
        self.base.table.setColumnHidden(0, True)

        self.base.total.setText("---")

    def on_edit_clicked(self):
        try:
            self.get_data()
            self.open_edit_dialog()
        except TypeError:
            QMessageBox.critical(self, "Erreur", "Veuillez choisir un ligne d'abord")

    def show_info(self):
        self.base.nb_line.setText(str(len(self.model.get_data())))

    def select(self):
        index = self.base.table.currentIndex()
        if index.isValid():
            self.row = index.row()
            self.identifier = self.model.get_data()[self.row].id

    def open_edit_dialog(self):
        if not self.identifier:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            return
        self.edit_vehicle_dialog()

    def get_data(self):
        code = self.model.get_data()[self.row].code
        plate_number = self.model.get_data()[self.row].plate_number
        series_number = self.model.get_data()[self.row].series_number
        buy_price = self.model.get_data()[self.row].buy_price
        sell_price = self.model.get_data()[self.row].sell_price
        in_service = self.model.get_data()[self.row].in_service
        end_insurance = self.model.get_data()[self.row].end_insurance
        price_insurance = self.model.get_data()[self.row].price_insurance
        end_visite_technique = self.model.get_data()[self.row].end_visite_technique
        price_visite_technique = self.model.get_data()[self.row].price_visite_technique
        end_vignette = self.model.get_data()[self.row].end_vignette
        price_vignette = self.model.get_data()[self.row].price_vignette

        self.fill_edit_dialog(code, plate_number, series_number, buy_price, sell_price, in_service, end_insurance, 
                              price_insurance, end_visite_technique, price_visite_technique, end_vignette, price_vignette)

    def filter_function(self):
        op_mapping = {"=": "eq", ">": "gt", "<": "lt", ">=": "gte", "<=": "lte", "!=": "ne"}

        plate_number = self.base.search_name.text()
        plate_number = plate_number if plate_number else None

        insurance = self.filter.end_insurance.date().toPyDate()
        insurance = insurance if insurance >= date.today() else None

        visite_technique = self.filter.end_visite_technique.date().toPyDate()
        visite_technique = visite_technique if visite_technique >= date.today() else None

        vignette = self.filter.end_vignette.date().toPyDate()
        vignette = vignette if vignette >= date.today() else None

        buy_op = self.filter.op_buy.currentText()
        buy_op = op_mapping[buy_op] if buy_op else None

        buy_price = self.filter.buy_price.value()
        buy_price = buy_price if buy_price else None

        sell_op = self.filter.op_sell.currentText()
        sell_op = op_mapping[sell_op] if sell_op else None

        sell_price = self.filter.sell_price.value()
        sell_price = sell_price if sell_price else None

        in_service = self.filter.in_service.isChecked()

        self.filter_data(plate_number=plate_number, buy_price_op=buy_op, sell_price_op=sell_op, 
                         buy_price=buy_price, sell_price=sell_price,
                         insurance_date=insurance, visite_technique_date=visite_technique, vignette_date=vignette,
                         in_service=in_service)

    def reset_filter(self):
        self.base.search_name.clear()
        self.filter.end_insurance.setDate(QDate(2000, 1, 1))
        self.filter.end_visite_technique.setDate(QDate(2000, 1, 1))
        self.filter.end_vignette.setDate(QDate(2000, 1, 1))
        self.filter.op_buy.setCurrentIndex(0)
        self.filter.op_sell.setCurrentIndex(0)
        self.filter.in_service.setChecked(True)

        self.filter_function()