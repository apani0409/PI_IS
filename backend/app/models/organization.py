"""Organizational structure models."""
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Organization(Base):
    """Organization model representing a tenant in the multi-tenant system.
    
    This is the root entity for multi-tenancy. Each organization is isolated
    and can only access their own data. Users belong to one organization.
    
    Multi-tenancy Strategy:
    - Row-level security: Users can only see/modify records belonging to their organization
    - Explicit organization_id on related tables
    - Authorization checks enforce organization isolation
    - Admins within an org can only manage their org
    """
    
    __tablename__ = "organizations"
    __table_args__ = (UniqueConstraint("name", name="uq_organization_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False, index=True)
    description = Column(String(1000))
    code = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(20), nullable=True)
    address = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    users = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    areas = relationship("Area", back_populates="organization", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name='{self.name}', code='{self.code}')>"


class Area(Base):
    """Area model representing organizational areas within an organization."""
    
    __tablename__ = "areas"
    __table_args__ = (UniqueConstraint("organization_id", "name", name="uq_organization_area_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500))
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization", back_populates="areas")
    departments = relationship("Department", back_populates="area", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Area(id={self.id}, name='{self.name}', organization_id={self.organization_id})>"


class Department(Base):
    """Department model linked to areas."""
    
    __tablename__ = "departments"
    __table_args__ = (UniqueConstraint("organization_id", "area_id", "name", name="uq_org_area_department_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500))
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    area_id = Column(Integer, ForeignKey("areas.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    area = relationship("Area", back_populates="departments")
    sections = relationship("Section", back_populates="department", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Department(id={self.id}, name='{self.name}', organization_id={self.organization_id}, area_id={self.area_id})>"


class Section(Base):
    """Section model linked to departments."""
    
    __tablename__ = "sections"
    __table_args__ = (UniqueConstraint("organization_id", "department_id", "name", name="uq_org_department_section_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500))
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    department = relationship("Department", back_populates="sections")
    units = relationship("Unit", back_populates="section", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Section(id={self.id}, name='{self.name}', organization_id={self.organization_id}, department_id={self.department_id})>"


class Unit(Base):
    """Unit model linked to sections."""
    
    __tablename__ = "units"
    __table_args__ = (UniqueConstraint("organization_id", "section_id", "name", name="uq_org_section_unit_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500))
    
    # Foreign Keys
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    section_id = Column(Integer, ForeignKey("sections.id"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    organization = relationship("Organization")
    section = relationship("Section", back_populates="units")
    positions = relationship("Position", back_populates="unit", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Unit(id={self.id}, name='{self.name}', organization_id={self.organization_id}, section_id={self.section_id})>"
