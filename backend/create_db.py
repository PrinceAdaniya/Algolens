"""
create_db.py
------------
One-time setup script. Run this once to create all database tables defined in
models.py inside the SQLite file (algolens.db).

Usage (from the backend/ folder, with the venv active):
    python create_db.py

Base.metadata.create_all() looks at every model that inherits from Base and
creates the corresponding table if it does not already exist.
"""

from app.database import engine, Base
from app import models  # noqa: F401  (imported so the models register on Base)

Base.metadata.create_all(bind=engine)

print("Database tables created (or already existed).")