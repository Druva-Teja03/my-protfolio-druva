"""
==============================================================================
FILE: database.py
==============================================================================

PURPOSE:
Configures the SQLite database engine and SQLAlchemy session management.
It establishes how our Python application communicates with the database file.

RESPONSIBILITIES:
1. Define the database file path (stores data inside data/portfolio.db locally,
   or /tmp/portfolio.db when deployed on Vercel's read-only filesystem).
2. Create the SQLAlchemy Engine object (the connection pool).
3. Create the SessionLocal class (creates individual database sessions).
4. Provide a 'get_db' dependency function for FastAPI route handlers.

CONNECTED FILES:
- models.py: Uses the 'Base' declarative class defined here to create database tables.
- routes.py: Imports 'get_db' to read and write contact submissions during API calls.
- main.py: Imports 'engine' and 'Base' to automatically create database tables on startup.
==============================================================================
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# -----------------------------------------------------------------------------
# STEP 1: Determine the Database Location
# -----------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if os.environ.get("VERCEL"):
    # Vercel's /var/task directory is read-only; /tmp is the writable directory
    SQLALCHEMY_DATABASE_URL = "sqlite:////tmp/portfolio.db"
elif os.getenv("DATABASE_URL"):
    SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")
    if SQLALCHEMY_DATABASE_URL.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgres://", "postgresql://", 1)
else:
    DATA_DIR = os.path.join(BASE_DIR, "data")
    os.makedirs(DATA_DIR, exist_ok=True)
    DB_FILE_PATH = os.path.join(DATA_DIR, "portfolio.db")
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_FILE_PATH}"

# -----------------------------------------------------------------------------
# STEP 2: Create the SQLAlchemy Engine
# -----------------------------------------------------------------------------
connect_args = {"check_same_thread": False} if SQLALCHEMY_DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args=connect_args
)

# -----------------------------------------------------------------------------
# STEP 3: Create the Session Factory
# -----------------------------------------------------------------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# -----------------------------------------------------------------------------
# STEP 4: Create the Declarative Base
# -----------------------------------------------------------------------------
Base = declarative_base()


# -----------------------------------------------------------------------------
# STEP 5: Dependency Function for FastAPI Routes
# -----------------------------------------------------------------------------
def get_db():
    """
    Provides an isolated, clean database session for each incoming HTTP request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()