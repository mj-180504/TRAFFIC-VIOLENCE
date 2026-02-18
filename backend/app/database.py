"""Database configuration and session management."""
import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import settings

# Determine database URL - use SQLite if PostgreSQL not available
database_url = settings.database_url

# Check if PostgreSQL is available, fallback to SQLite
try:
    # Try to connect to PostgreSQL
    test_engine = create_engine(database_url, pool_pre_ping=True)
    test_engine.connect().close()
    print("Using PostgreSQL database")
except Exception as e:
    # Fallback to SQLite
    db_path = os.path.join(os.path.dirname(__file__), "..", "wrongway.db")
    database_url = f"sqlite:///{db_path}"
    print(f"PostgreSQL not available, using SQLite: {db_path}")

# Create engine
if "sqlite" in database_url:
    engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20
    )

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    from app.models import video, violation
    
    # Drop all tables and recreate for clean slate
    try:
        Base.metadata.drop_all(bind=engine)
    except:
        pass
    
    Base.metadata.create_all(bind=engine)
