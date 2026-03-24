from PyQt6.QtCore import QSettings
import datetime

settings = QSettings("OneClick", "ManagementApp")

keys = ["contract", "insurance", "vignette", "tech_inspection", "last_checked", "notified_on"]

def set_settings(key, value):
    if key not in keys:
        raise ValueError(f"Invalid key: {key}")
    settings.setValue(key, value)

def get_settings(key):
    if key not in keys:
        raise ValueError(f"Invalid key: {key}")
    return settings.value(key)

