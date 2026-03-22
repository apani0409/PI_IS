"""Reference tables for Function categorical data."""
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.db.base import Base


class FunctionType(Base):
    """FunctionType reference table for categorizing functions."""
    
    __tablename__ = "function_types"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships (defined in function.py to avoid circular imports)
    
    def __repr__(self) -> str:
        return f"<FunctionType(id={self.id}, name='{self.name}')>"


class Frequency(Base):
    """Frequency reference table for function frequency patterns."""
    
    __tablename__ = "frequencies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships (defined in function.py to avoid circular imports)
    
    def __repr__(self) -> str:
        return f"<Frequency(id={self.id}, name='{self.name}')>"
