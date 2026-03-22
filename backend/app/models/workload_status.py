"""Reference tables for Workload categorical data."""
from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.db.base import Base


class WorkloadStatus(Base):
    """WorkloadStatus reference table for workload approval states."""
    
    __tablename__ = "workload_statuses"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships (defined in workload.py to avoid circular imports)
    
    def __repr__(self) -> str:
        return f"<WorkloadStatus(id={self.id}, name='{self.name}')>"
