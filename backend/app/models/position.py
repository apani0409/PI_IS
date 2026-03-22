"""Position and PositionType models."""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Table, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


# Association table for Position <-> Function many-to-many relationship
position_functions = Table(
    "position_functions",
    Base.metadata,
    Column("position_id", Integer, ForeignKey("positions.id"), primary_key=True),
    Column("function_id", Integer, ForeignKey("functions.id"), primary_key=True),
)


class PositionType(Base):
    """PositionType model representing types of positions."""
    
    __tablename__ = "position_types"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    positions = relationship("Position", back_populates="position_type", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<PositionType(id={self.id}, name='{self.name}')>"


class Position(Base):
    """Position model representing job positions/puestos in organizational units."""
    
    __tablename__ = "positions"
    __table_args__ = (UniqueConstraint("organization_id", "unit_id", "name", name="uq_org_unit_position_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500))
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    position_type_id = Column(Integer, ForeignKey("position_types.id"), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    position_type = relationship("PositionType", back_populates="positions")
    unit = relationship("Unit", back_populates="positions")
    users = relationship("User", back_populates="position")
    functions = relationship(
        "Function",
        secondary=position_functions,
        back_populates="positions"
    )
    
    def __repr__(self) -> str:
        return f"<Position(id={self.id}, name='{self.name}', organization_id={self.organization_id}, unit_id={self.unit_id}, position_type_id={self.position_type_id})>"
