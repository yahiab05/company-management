from gui.gui_pyhon.equipment_gui import EquipmentGui
from models.managers.equipment_manager import EquipmentManager

from PyQt6.QtWidgets import QMessageBox


class EquipmentControl(EquipmentGui, EquipmentManager):
    def __init__(self):
        super().__init__()

        self.base.add_btn.clicked.connect(self.add_equipment_dialog)
        self.base.edit_btn.clicked.connect(self.on_edit_clicked)
        self.base.table.clicked.connect(self.select)
        self.base.delete_btn.clicked.connect(self.del_security)
        self.base.folder_btn.setHidden(True)
        self.base.search_btn.clicked.connect(self.filter_funtion)
        self.base.reset_btn.clicked.connect(self.reset_filter)

        self.base.print_btn.clicked.connect(self.print_table)
        self.base.excel_btn.clicked.connect(self.excel_table)

        self.load_data()
        self.show_info()

        self.model.modelReset.connect(self.show_info)

        self.row = None

        self.base.table.setModel(self.model)
        self.base.table.setColumnHidden(0, True)

        self.reset_filter()

    def on_edit_clicked(self):
        try:
            self.get_data()
            self.open_edit_dialog()
        except TypeError:
            QMessageBox.critical(self, "Erreur", "Veuillez choisir un ligne d'abord")

    def show_info(self):
        self.base.nb_line.setText(str(len(self.model.get_data())))
        total = self.model.sum_column("price")
        self.base.total.setText(str(total))

    def select(self):
        index = self.base.table.currentIndex()
        if index.isValid():
            self.row = index.row()
            self.identifier = self.model._data[self.row].id

    def open_edit_dialog(self):
        if self.identifier:
            self.edit_equipment_dialog()
        else:
            QMessageBox.critical(self.add_dialog, "Error", "Please select an row")
            

    def get_data(self):
        storage_code = self.model._data[self.row].storage_code
        name = self.model._data[self.row].name
        family = self.model._data[self.row].family
        price = self.model._data[self.row].price
        state = self.model._data[self.row].state
        fournisseur = self.model._data[self.row].fournisseur
        linked_to = self.model._data[self.row].linked_to

        self.fill_edit_dialog(storage_code, name, family, price, state, fournisseur, linked_to)

        
    def filter_funtion(self):
        op_mapping = {"=": "eq", ">": "gt", "<": "lt", ">=": "gte", "<=": "lte", "!=": "ne"}

        name = self.base.search_name.text()
        name = name if name else None

        price_op = self.filter.op.currentText()
        price_op = op_mapping[price_op] if price_op else None
        price = self.filter.price.value()
        price = price if price != 0 and price_op else None

        state = self.filter.state.currentText()
        state = state if state else None

        family = self.filter.family.currentText()
        family = family if family else None

        fournisseur = self.filter.fournisseur.currentText()
        fournisseur = fournisseur if fournisseur else None

        linked_to = self.filter.linked_to.currentText()
        linked_to = linked_to if linked_to else None

        self.filter_data(name=name, price=price, price_op=price_op, state=state, 
                                 fournisseur=fournisseur, linked_to=linked_to, family=family)
        
    def reset_filter(self):
        self.base.search_name.clear()
        self.filter.price.setValue(0)
        self.filter.op.setCurrentIndex(0)
        self.filter.state.setCurrentIndex(-1)
        self.filter.fournisseur.setCurrentIndex(-1)
        self.filter.linked_to.setCurrentIndex(-1)
        self.filter.family.setCurrentIndex(-1)

        self.filter_funtion()