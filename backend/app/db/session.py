"""
Database session management and engine configuration.
Supports both SQLite and Oracle databases.
"""
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings


def _create_engine() -> Engine:
    """
    Create SQLAlchemy engine based on configuration.
    
    Returns:
        Engine: SQLAlchemy Engine instance
    """
    database_url = settings.get_database_url()
    
    # Engine options
    engine_options = {
        "echo": settings.sqlalchemy_echo,
        "pool_size": settings.pool_size,
        "max_overflow": settings.max_overflow,
    }
    
    # SQLite-specific options
    if settings.db_driver == "sqlite":
        engine_options["connect_args"] = {"check_same_thread": False}
    
    engine = create_engine(database_url, **engine_options)
    
    # SQLite specific configuration
    if settings.db_driver == "sqlite":
        @event.listens_for(Engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            """Enable foreign keys in SQLite."""
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    
    return engine


engine = _create_engine()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency injection function for database sessions.
    
    Yields:
        Session: SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
