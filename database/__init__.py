from .database import engine
from .models import Base

# Automatically create tables if they don't exist
Base.metadata.create_all(bind=engine)
