import sys
from datetime import date, datetime

from PyQt6.QtGui import QTextDocument, QPageSize
from PyQt6.QtPrintSupport import QPrinter, QPrintPreviewDialog
from PyQt6.QtWidgets import QFileDialog, QWidget, QVBoxLayout, QPushButton, QApplication
from xlsxwriter import Workbook, exceptions

def export_to_excel(parent, headers, data):
    file = QFileDialog.getSaveFileName(parent, 'Save file', '', '*.xlsx')
    try:
        book = Workbook(file[0])
        sheet = book.add_worksheet("dataimported")

        # initialize rows and columns of the worksheet
        row = 0
        col = 0

        # Insert the columns name in to the excel
        for heading in headers:
            sheet.write(row, col, heading)
            col += 1
        # Create a For loop to iterate through each entries in the db file
        for entry in data:
            row += 1
            col = 0
            for data_val in entry:
                if isinstance(data_val, (datetime, date)):
                    # Convert to Excel datetime with a format
                    sheet.write_datetime(row, col, data_val, book.add_format({'num_format': 'yyyy-mm-dd'}))
                else:
                    sheet.write(row, col, data_val)
                col += 1

        book.close()
    except exceptions.FileCreateError:
        pass


class PrintPreviewDemo(QWidget):
    def __init__(self, title, header, data):
        super().__init__()

        # Example dynamic data
        self.title = title
        self.headers = header
        self.data = data

    def show_preview(self):
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        preview = QPrintPreviewDialog(printer, self)
        preview.paintRequested.connect(lambda p: self.print_preview(p))
        preview.exec()

    def build_html(self, title, headers, data):
        """Build a full dynamic invoice HTML with CSS."""

        css = """
        <style>
        @page {
            size: A4;
            margin: 20mm;
        }
        body {
            margin: 0;
            padding: 0;
            font-family: Arial, sans-serif;
        }
        .content {
            width: 100%;
            padding: 20mm;
            box-sizing: border-box;
            background-color: #f9f9f9;
            border: 1px solid #ccc;
            margin: 20px auto;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        
        html {
          color: #14213d;
          font-family: Source Sans Pro, sans-serif;
          font-size: 11pt;
          line-height: 1.6;
        }

        h1 {
          color: #1ee494;
          font-family: Pacifico, cursive;
          font-size: 32pt;
          margin: 0 0 20px 0;
          text-align: center;
        }

        table {
          border-collapse: collapse;
          width: 100%;
          table-layout: fixed;
          font-size: 11pt;
          margin: 0 auto;
        }

        th {
          border-bottom: 0.3mm solid #a9a;
          color: #333;
          font-size: 12pt;
          font-weight: bold;
          padding: 10px;
          text-transform: uppercase;
          background-color: #f2f2f2;
        }

        td {
          padding: 8px;
          vertical-align: middle;
        }

        td:last-of-type {
          color: #1ee494;
          font-weight: bold;
          text-align: right;
        }

        th, td {
          text-align: center;
          width: 100%;
        }

        th:first-of-type, td:first-of-type {
          text-align: left;
        }
        </style>
        """

        # --- Build table header ---
        table_header_html = "<thead><tr>"
        for h in headers:
            table_header_html += f"<th>{h}</th>"
        table_header_html += "</tr></thead>"

        # --- Build table body ---
        table_body_html = "<tbody>"
        for row in data:
            table_body_html += "<tr>"
            for cell in row:
                table_body_html += f"<td>{cell}</td>"
            table_body_html += "</tr>"
        table_body_html += "</tbody>"

        # --- Put everything together ---
        html = f"""
        <html lang="en">
          <head>
            <meta charset="utf-8">
            <title>{title}</title>
            {css}
          </head>

          <body>
            <h1>{title}</h1>
            <br>
            <table>
              {table_header_html}
              {table_body_html}
            </table>

          </body>
        </html>
        """
        return html

    def print_preview(self, printer):
        """Render HTML into preview"""
        doc = QTextDocument()
        html = self.build_html(self.title, self.headers, self.data)
        doc.setHtml(html)
        doc.print(printer)

if __name__ == "__main__":
    # Example usage:
    app = QApplication(sys.argv)
    window = PrintPreviewDemo()
    window.resize(400, 200)
    window.show()
    sys.exit(app.exec())
