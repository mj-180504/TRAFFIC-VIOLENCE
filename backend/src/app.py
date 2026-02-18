"""
src.app - Application Package

This file makes the app/ directory importable as src.app
The actual application code is in backend/app/
"""

# Re-export from app package
from app.config import settings
from app.database import get_db, init_db, Base, engine, SessionLocal

__all__ = [
    'settings',
    'get_db', 
    'init_db',
    'Base',
    'engine',
    'SessionLocal'
]
