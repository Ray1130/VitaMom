"""
Database Configuration and Connection
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import logging
import os

logger = logging.getLogger(__name__)

# Database URL
DATABASE_TYPE = os.getenv("DATABASE_TYPE", "sqlite")  # sqlite or postgresql

if DATABASE_TYPE == "sqlite":
    SQLALCHEMY_DATABASE_URL = "sqlite:///./momcare.db"
    engine_kwargs = {"connect_args": {"check_same_thread": False}}
else:
    SQLALCHEMY_DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://momcare:momcare123@localhost:5432/momcare"
    )
    engine_kwargs = {"echo": False, "pool_pre_ping": True}

# Create engine
engine = create_engine(SQLALCHEMY_DATABASE_URL, **engine_kwargs)

# Session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database - create all tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise
