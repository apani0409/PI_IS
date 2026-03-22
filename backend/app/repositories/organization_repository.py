"""Organization repository layer for database operations."""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.organization import Organization


class OrganizationRepository:
    """Repository for Organization model database operations."""
    
    @staticmethod
    def get_by_id(db: Session, organization_id: int) -> Organization | None:
        """Get organization by ID.
        
        Args:
            db: Database session
            organization_id: Organization ID to retrieve
            
        Returns:
            Organization object or None if not found
        """
        return db.query(Organization).filter(Organization.id == organization_id).first()
    
    @staticmethod
    def get_by_code(db: Session, code: str) -> Organization | None:
        """Get organization by code.
        
        Args:
            db: Database session
            code: Organization code
            
        Returns:
            Organization object or None if not found
        """
        return db.query(Organization).filter(Organization.code == code).first()
    
    @staticmethod
    def get_by_name(db: Session, name: str) -> Organization | None:
        """Get organization by name.
        
        Args:
            db: Database session
            name: Organization name
            
        Returns:
            Organization object or None if not found
        """
        return db.query(Organization).filter(Organization.name == name).first()
    
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[Organization]:
        """Get all organizations with pagination.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum records to return
            
        Returns:
            List of Organization objects
        """
        return db.query(Organization).offset(skip).limit(limit).all()
    
    @staticmethod
    def create(db: Session, name: str, code: str, **kwargs) -> Organization:
        """Create new organization.
        
        Args:
            db: Database session
            name: Organization name
            code: Organization code
            **kwargs: Additional fields (description, email, phone, address)
            
        Returns:
            Created Organization object
        """
        organization = Organization(name=name, code=code, **kwargs)
        db.add(organization)
        db.commit()
        db.refresh(organization)
        return organization
    
    @staticmethod
    def update(db: Session, organization_id: int, **kwargs) -> Organization | None:
        """Update organization.
        
        Args:
            db: Database session
            organization_id: Organization ID to update
            **kwargs: Fields to update
            
        Returns:
            Updated Organization object or None if not found
        """
        organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if organization:
            for key, value in kwargs.items():
                if value is not None and hasattr(organization, key):
                    setattr(organization, key, value)
            db.commit()
            db.refresh(organization)
        return organization
    
    @staticmethod
    def delete(db: Session, organization_id: int) -> bool:
        """Delete organization.
        
        Args:
            db: Database session
            organization_id: Organization ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        organization = db.query(Organization).filter(Organization.id == organization_id).first()
        if organization:
            db.delete(organization)
            db.commit()
            return True
        return False
    
    @staticmethod
    def check_name_exists(db: Session, name: str, exclude_organization_id: int | None = None) -> bool:
        """Check if organization name already exists (excluding specific org).
        
        Args:
            db: Database session
            name: Organization name to check
            exclude_organization_id: Organization ID to exclude from check (for updates)
            
        Returns:
            True if name exists, False otherwise
        """
        query = db.query(Organization).filter(Organization.name == name)
        
        if exclude_organization_id is not None:
            query = query.filter(Organization.id != exclude_organization_id)
        
        return query.first() is not None
    
    @staticmethod
    def check_code_exists(db: Session, code: str, exclude_organization_id: int | None = None) -> bool:
        """Check if organization code already exists (excluding specific org).
        
        Args:
            db: Database session
            code: Organization code to check
            exclude_organization_id: Organization ID to exclude from check (for updates)
            
        Returns:
            True if code exists, False otherwise
        """
        query = db.query(Organization).filter(Organization.code == code)
        
        if exclude_organization_id is not None:
            query = query.filter(Organization.id != exclude_organization_id)
        
        return query.first() is not None
    
    @staticmethod
    def get_count(db: Session) -> int:
        """Get total count of organizations.
        
        Args:
            db: Database session
            
        Returns:
            Total number of organizations
        """
        return db.query(func.count(Organization.id)).scalar() or 0
    
    @staticmethod
    def get_user_count(db: Session, organization_id: int) -> int:
        """Get count of users in organization.
        
        Args:
            db: Database session
            organization_id: Organization ID
            
        Returns:
            Number of users in organization
        """
        return db.query(func.count(Organization.users)).filter(
            Organization.id == organization_id
        ).scalar() or 0
    
    @staticmethod
    def get_with_stats(db: Session, organization_id: int) -> Organization | None:
        """Get organization with related stats.
        
        Args:
            db: Database session
            organization_id: Organization ID
            
        Returns:
            Organization object with loaded relationships
        """
        return db.query(Organization).filter(
            Organization.id == organization_id
        ).first()
