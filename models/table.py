# table_model.py
from PyQt6.QtCore import Qt, QAbstractTableModel, QVariant

class TableModel(QAbstractTableModel):
    def __init__(self, data, headers, attr):
        super().__init__()
        self._original_data = data  # Unfiltered data
        self._data = data[:]        # Displayed (filtered/sorted) data
        self.headers = headers
        self.attr = attr

    def sum_column(self, column_name: str):
        """Return the sum of a numeric column in the filtered data."""
        total = 0
        for item in self._data:
            value = getattr(item, column_name, 0)
            if isinstance(value, (int, float)):
                total += value
        return total

    def data(self, index, role):
        if role == Qt.ItemDataRole.DisplayRole:
            obj = self._data[index.row()]
            attr_name = self.attr[index.column()]  # if headers exactly match attribute names
            value = getattr(obj, attr_name)
            return str(value)
        return QVariant()

    def get_data(self):
        return self._data
    
    def rowCount(self, index):
        return len(self._data)

    def columnCount(self, index):
        return len(self.headers)

    def headerData(self, section, orientation, role):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self.headers[section]
            else:
                return str(section + 1)
        return QVariant()

    def update_data(self, data):
        self.beginResetModel()
        self._original_data = data[:]
        self._data = data[:]
        self.endResetModel()

    def sort(self, column, order):
        self.layoutAboutToBeChanged.emit()
        self._data.sort(key=lambda x: x[column], reverse=order == Qt.SortOrder.DescendingOrder)
        self.layoutChanged.emit()

    def filter(self, text):
        self.layoutAboutToBeChanged.emit()
        if text:
            self._data = [row for row in self._original_data if text.lower() in map(str.lower, map(str, row))]
        else:
            self._data = self._original_data[:]
        self.layoutChanged.emit()
