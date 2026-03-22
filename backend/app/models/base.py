"""Base mixin classes for common model fields."""
from datetime import datetime
from sqlalchemy import Column, DateTime, Integer
from sqlalchemy.orm import DeclarativeBase


class TimestampMixin:
    """Mixin for timestamp fields (created_at, updated_at)."""
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class BaseModel(DeclarativeBase):
    """Base for all models with common utilities."""
    
    pass
