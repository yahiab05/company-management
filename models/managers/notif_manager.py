from database.models import Notification, Staff, Vehicle
from database.database import SessionLocal
from models.settings.settings_manager import get_settings, set_settings

from datetime import date as d
from datetime import timedelta

from PyQt6.QtWidgets import QMessageBox

class NotificationManager:
    db = SessionLocal()
    def __init__(self):
        pass

    def check_for_notifications(self):
        date = get_settings("last_checked")
        while date <= d.today():
            try:
                self.check_contract_notifications(date)
                self.check_insurance_notifications(date)
                self.check_vignette_notifications(date)
                self.check_tech_inspection_notifications(date)
                date += timedelta(days=1)
            except Exception as e:
                QMessageBox.critical(None, "Error", f"Error checking for notifications: {e}")
                return
        set_settings("last_checked", d.today())
    
    def check_contract_notifications(self, date=None):
        days_to_add = get_settings("contract")
        new_date = date + timedelta(days=days_to_add)
        contracts = Staff.get_contract_dates(self.db, new_date)
        contracts_ended = Staff.get_contract_ended(self.db, date)
        for contract in contracts:
            Notification.add_notification(db=self.db, title="End of Contract", 
                message=f"Contract for {contract.name} will end on {contract.contract_ending}",
                due_date=contract.contract_ending)
        for contract in contracts_ended:
            Notification.add_notification(db=self.db, title="Contract ended",
                message=f"The contract for {contract.name} ended on the {contract.contract_ending}",
                due_date=contract.contract_ending, bg=True)

    def check_insurance_notifications(self, date):
        days_to_add = get_settings("insurance")
        new_date = date + timedelta(days=days_to_add)
        insurances = Vehicle.get_insurance_dates(self.db, new_date)
        insurances_ended = Vehicle.get_insurance_ended(self.db, date)
        for insurance in insurances:
            Notification.add_notification(db=self.db, title="End of Insurance", 
                message=f"Insurance for the car with the plate number {insurance.plate_number} will end on {insurance.end_insurance}",
                due_date=insurance.end_insurance)
        for insurance in insurances_ended:
            Notification.add_notification(db=self.db, title="Insurance ended",
                message=f"The insurance of the car with plate number {insurance.plate_number} ended on {insurance.end_insurance}",
                due_date=insurance.end_insurance, bg=True)

    def check_vignette_notifications(self, date):
        days_to_add = get_settings("vignette")
        new_date = date + timedelta(days=days_to_add)
        vignettes = Vehicle.get_vignette_dates(self.db, new_date)
        vignettes_ended = Vehicle.get_vignette_ended(self.db, date)
        for vignette in vignettes:
            Notification.add_notification(db=self.db, title="End of Vignette", 
                message=f"Vignette for the car with the plate number {vignette.plate_number} will end on {vignette.end_vignette}",
                due_date=vignette.end_vignette)
        for vignette in vignettes_ended:
            Notification.add_notification(db=self.db, title="Vignette Ended",
                message=f"Vignette for the car with the plate number {vignette.plate_number} ended on {vignette.end_vignette}",
                due_date=vignette.end_vignette, bg=True)

    def check_tech_inspection_notifications(self, date):
        days_to_add = get_settings("tech_inspection")
        new_date = date + timedelta(days=days_to_add)
        inspections = Vehicle.get_tech_inspection_dates(self.db, new_date)
        inspections_ended = Vehicle.get_tech_inspection_ended(self.db, date)
        for inspection in inspections:
            Notification.add_notification(db=self.db, title="End of Tech Inspection", 
                message=f"Tech Inspection for the car with the plate number {inspection.plate_number} will end on {inspection.end_visite_technique}",
                due_date=inspection.end_visite_technique)
        for inspection in inspections_ended:
            Notification.add_notification(db=self.db, title="Tech Inspection ended",
                message=f"Tech Inspection for the car with the plate number {inspection.plate_number} ended on {inspection.end_visite_technique}",
                due_date=inspection.end_visite_technique, bg=True)
