"""Function model for workload functions."""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Function(Base):
    """Function model representing organizational functions/tasks.
    
    Functions are organization-specific and linked to positions within that organization.
    """
    
    __tablename__ = "functions"
    __table_args__ = (UniqueConstraint("organization_id", "name", name="uq_org_function_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500))
    
    # Foreign Keys to reference tables
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    function_type_id = Column(Integer, ForeignKey("function_types.id"), nullable=False)
    frequency_id = Column(Integer, ForeignKey("frequencies.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    function_type = relationship("FunctionType", foreign_keys=[function_type_id])
    frequency = relationship("Frequency", foreign_keys=[frequency_id])
    positions = relationship(
        "Position",
        secondary="position_functions",
        back_populates="functions"
    )
    
    def __repr__(self) -> str:
        return f"<Function(id={self.id}, name='{self.name}', organization_id={self.organization_id}, function_type_id={self.function_type_id}, frequency_id={self.frequency_id})>"
