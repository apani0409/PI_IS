"""Workload and RestTime models for tracking work hours and rest."""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Date, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, date
from app.db.base import Base


class Workload(Base):
    """Workload (Carga) model for tracking user hours per function.
    
    Workloads are automatically organization-scoped through the user's organization.
    """
    
    __tablename__ = "workloads"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "user_id",
            "function_id",
            "week_date",
            name="uq_org_user_function_week"
        ),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    function_id = Column(Integer, ForeignKey("functions.id"), nullable=False)
    status_id = Column(Integer, ForeignKey("workload_statuses.id"), nullable=False)
    
    # Time tracking
    week_date = Column(Date, nullable=False, index=True)  # Date of start of week
    normal_hours = Column(Float, default=0.0, nullable=False)
    extra_hours = Column(Float, default=0.0, nullable=False)
    justification = Column(String(500))  # Justification for extra hours
    manager_aware = Column(String(255))  # Manager awareness notes/comments
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    user = relationship("User", back_populates="workloads")
    function = relationship("Function")
    status = relationship("WorkloadStatus")
    
    def __repr__(self) -> str:
        return (
            f"<Workload(id={self.id}, organization_id={self.organization_id}, user_id={self.user_id}, function_id={self.function_id}, "
            f"week={self.week_date}, normal={self.normal_hours}, extra={self.extra_hours}, status_id={self.status_id})>"
        )


class RestTime(Base):
    """RestTime model for tracking rest hours (coffee, lunch, permissions).
    
    Rest times are automatically organization-scoped through the user's organization.
    """
    
    __tablename__ = "rest_times"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "user_id",
            "week_date",
            name="uq_org_user_rest_week"
        ),
    )
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Time tracking
    week_date = Column(Date, nullable=False, index=True)  # Date of start of week
    coffee_hours = Column(Float, default=0.0, nullable=False)
    lunch_hours = Column(Float, default=0.0, nullable=False)
    permission_hours = Column(Float, default=0.0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    user = relationship("User", back_populates="rest_times")
    
    def __repr__(self) -> str:
        return (
            f"<RestTime(id={self.id}, organization_id={self.organization_id}, user_id={self.user_id}, week={self.week_date}, "
            f"coffee={self.coffee_hours}, lunch={self.lunch_hours}, permission={self.permission_hours})>"
        )
