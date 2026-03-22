"""Organization service layer with business logic."""
from sqlalchemy.orm import Session
from app.repositories.organization_repository import OrganizationRepository


class OrganizationService:
    """Service layer for organization operations with business logic."""
    
    @staticmethod
    def get_organization(db: Session, organization_id: int) -> dict | None:
        """Get organization with enriched data.
        
        Args:
            db: Database session
            organization_id: Organization ID
            
        Returns:
            Organization dict with stats or None if not found
        """
        org = OrganizationRepository.get_with_stats(db, organization_id)
        if not org:
            return None
        
        return {
            "id": org.id,
            "name": org.name,
            "code": org.code,
            "description": org.description,
            "email": org.email,
            "phone": org.phone,
            "address": org.address,
            "created_at": org.created_at,
            "updated_at": org.updated_at,
            "user_count": len(org.users) if org.users else 0,
            "area_count": len(org.areas) if org.areas else 0,
        }
    
    @staticmethod
    def get_all_organizations(db: Session, skip: int = 0, limit: int = 100) -> tuple[list[dict], int]:
        """Get all organizations with stats.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum records to return
            
        Returns:
            Tuple of (organizations list, total count)
        """
        orgs = OrganizationRepository.get_all(db, skip, limit)
        total = OrganizationRepository.get_count(db)
        
        return [
            {
                "id": org.id,
                "name": org.name,
                "code": org.code,
                "description": org.description,
                "email": org.email,
                "phone": org.phone,
                "address": org.address,
                "created_at": org.created_at,
                "updated_at": org.updated_at,
                "user_count": len(org.users) if org.users else 0,
            }
            for org in orgs
        ], total
    
    @staticmethod
    def create_organization(
        db: Session,
        name: str,
        code: str,
        description: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        address: str | None = None,
    ) -> tuple[dict | None, str | None]:
        """Create new organization with validation.
        
        Args:
            db: Database session
            name: Organization name
            code: Organization code
            description: Organization description
            email: Organization email
            phone: Organization phone
            address: Organization address
            
        Returns:
            Tuple of (organization dict, error message) - one will be None
        """
        # Validate uniqueness
        if OrganizationRepository.check_name_exists(db, name):
            return None, "Organization name already exists"
        
        if OrganizationRepository.check_code_exists(db, code):
            return None, "Organization code already exists"
        
        # Create organization
        org = OrganizationRepository.create(
            db,
            name=name,
            code=code,
            description=description,
            email=email,
            phone=phone,
            address=address,
        )
        
        return OrganizationService.get_organization(db, org.id), None
    
    @staticmethod
    def update_organization(
        db: Session,
        organization_id: int,
        name: str | None = None,
        description: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        address: str | None = None,
    ) -> tuple[dict | None, str | None]:
        """Update organization with validation.
        
        Args:
            db: Database session
            organization_id: Organization ID
            name: New name (optional)
            description: New description (optional)
            email: New email (optional)
            phone: New phone (optional)
            address: New address (optional)
            
        Returns:
            Tuple of (organization dict, error message) - one will be None
        """
        # Check if organization exists
        org = OrganizationRepository.get_by_id(db, organization_id)
        if not org:
            return None, "Organization not found"
        
        # Validate name uniqueness if changing
        if name and name != org.name and OrganizationRepository.check_name_exists(db, name, organization_id):
            return None, "Organization name already exists"
        
        # Update organization
        update_data = {}
        if name is not None:
            update_data["name"] = name
        if description is not None:
            update_data["description"] = description
        if email is not None:
            update_data["email"] = email
        if phone is not None:
            update_data["phone"] = phone
        if address is not None:
            update_data["address"] = address
        
        if update_data:
            OrganizationRepository.update(db, organization_id, **update_data)
        
        return OrganizationService.get_organization(db, organization_id), None
    
    @staticmethod
    def delete_organization(db: Session, organization_id: int) -> tuple[bool, str | None]:
        """Delete organization.
        
        Args:
            db: Database session
            organization_id: Organization ID
            
        Returns:
            Tuple of (success: bool, error message)
        """
        org = OrganizationRepository.get_by_id(db, organization_id)
        if not org:
            return False, "Organization not found"
        
        # Check if organization has users (prevent deletion if occupied)
        if org.users:
            return False, "Cannot delete organization with active users. Remove or transfer users first."
        
        success = OrganizationRepository.delete(db, organization_id)
        return success, None
