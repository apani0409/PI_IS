"""Organization model for multi-tenant architecture."""
from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Organization(Base):
    """Organization model representing a tenant in the multi-tenant system.
    
    This is the root entity for multi-tenancy. Each organization is isolated
    and can only access their own data. Users belong to one organization.
    
    Multi-tenancy Strategy:
    - Row-level security: Users can only see/modify records belonging to their organization
    - Explicit organization_id on related tables (Area, Department, Section, Unit, Position)
    - Authorization checks enforce organization isolation
    - Admins within an org can only manage their org
    - Super-admins (future) could manage multiple orgs
    """
    
    __tablename__ = "organizations"
    __table_args__ = (UniqueConstraint("name", name="uq_organization_name"),)
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), unique=True, nullable=False, index=True)
    description = Column(String(1000))
    code = Column(String(50), unique=True, nullable=False, index=True)  # e.g., "ORG-001"
    
    # Contact information
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(20), nullable=True)
    address = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    users = relationship("User", back_populates="organization", cascade="all, delete-orphan")
    areas = relationship("Area", back_populates="organization", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Organization(id={self.id}, name='{self.name}', code='{self.code}')>"


# Update imports at bottom of file to avoid circular imports
# The User model will add: organization_id, organization relationship
# Area/Department/Section/Unit/Position models will add: organization_id references
