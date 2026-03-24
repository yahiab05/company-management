from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# Path to your SQLite database file
if os.name == "nt":  # Windows
    app_data_dir = os.getenv("APPDATA")  # usually C:\Users\Username\AppData\Roaming
else:  # Linux / macOS
    app_data_dir = os.path.expanduser("~/.local/share")

# Create a folder for your app inside AppData
app_folder = os.path.join(app_data_dir, "MyAppName")
os.makedirs(app_folder, exist_ok=True)

# Path to SQLite database
DB_PATH = os.path.join(app_folder, "database.db")

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

# Base class for models
Base = declarative_base()

# Create session factory
SessionLocal = sessionmaker(bind=engine)
