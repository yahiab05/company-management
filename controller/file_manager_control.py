from gui.gui_pyhon.popups.file_manager import FileManager

from PyQt6.QtWidgets import QFileDialog, QMessageBox

import sys
from os import listdir, path, makedirs, remove, startfile
from shutil import rmtree, copy2
from platform import system
from subprocess import run

class FileManagerControl(FileManager):
    def __init__(self, folder_path=None):
        super().__init__()

        self.dir.setText(folder_path)
        self.folder_path = folder_path

        self.show_files()

        self.add_btn.clicked.connect(self.add_file)
        self.delete_btn.clicked.connect(self.delete_file)
        self.files.itemDoubleClicked.connect(self.open_file)

    @staticmethod
    def create_folder(category, folder_name):
        if getattr(sys, 'frozen', False):
            base_dir = path.dirname(sys.executable)
        else:
            base_dir = path.dirname(path.abspath(__file__))

        dossier_path = path.join(base_dir, "dossier")
        makedirs(dossier_path, exist_ok=True)

        final_folder = path.join(dossier_path, category, folder_name)
        makedirs(final_folder, exist_ok=True)

        return path.abspath(final_folder)
    
    @staticmethod
    def delete_folder(folder_path):
        if path.exists(folder_path):
            rmtree(folder_path)

    
    def add_file(self):
        src_file, _ = QFileDialog.getOpenFileName(
            None,
            "Ajouter un fichier",
            "",
            "All Files (*);;PDF Files (*.pdf);;Text Files (*.txt)"
        )
        
        if path.exists(src_file):
            name = path.basename(src_file)
            dest_file = path.join(self.folder_path, name)

            if path.exists(dest_file):
                self.copy_security(src_file, dest_file)
            else:
                self.copy(src_file, dest_file)

    def copy_security(self, src_file, dest_file):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setText("This will overwrite the existing file")
        msg.setWindowTitle("Overwrite")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.button(QMessageBox.StandardButton.Yes).clicked.connect(lambda: self.copy(
            src_file, dest_file
        ))
        msg.exec()

    def copy(self, src_file, dest_file):
        copy2(src_file, dest_file)
        self.show_files()


    def show_files(self):
        if path.exists(self.folder_path):
            files = [f for f in listdir(self.folder_path) if path.isfile(path.join(self.folder_path, f))]
            self.files.clear()
            for file in files:
                self.files.addItem(file)

        else:
            self.files.clear()

    def delete_file(self):
        if self.files.currentRow() != -1:
            file = self.files.currentItem().text()
            self.files.takeItem(self.files.currentRow())
            file_path = path.join(self.folder_path, file)
            if path.exists(file_path):
                remove(file_path)


    def open_file(self):

        if self.files.currentRow() == -1:
            QMessageBox.critical(self, "Error", "Please select a file")
            return
        
        file_path = path.join(self.folder_path, self.files.currentItem().text())

        if system() == "Windows":
            startfile(file_path)
        
        elif system() == "Darwin":
            run(["open", file_path])

        elif system() == "Linux":
            run(["xdg-open", file_path])

        else:
            QMessageBox.critical(self, "Error", "Your OS is not supported")
        