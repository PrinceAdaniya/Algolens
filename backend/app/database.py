"""
database.py
-----------
Sets up the SQLAlchemy connection to our SQLite database.

Three things are created here and imported everywhere else:
  - engine:        the actual connection to the database file (the "phone line")
  - SessionLocal:  a factory that produces individual database sessions (a "phone call")
  - Base:          the parent class every ORM model inherits from
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Path to the local SQLite database file. "./algolens.db" means the file
# lives in the backend/ folder (wherever we run the app from).
DATABASE_URL = "sqlite:///./algolens.db"

# The engine is the core connection to the database.
# check_same_thread=False is required for SQLite when used with FastAPI,
# because FastAPI may access the connection from different threads.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

# SessionLocal is a factory: each call to SessionLocal() gives us a new
# session (one "conversation" with the database). We turn off autocommit
# and autoflush so we control exactly when data is written.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the class our models (User, Topic, Problem, Attempt) inherit from.
# SQLAlchemy uses it to keep track of all tables so it can create them.
Base = declarative_base()