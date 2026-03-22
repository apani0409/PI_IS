"""Area repository layer for database operations with multi-tenancy support.

All queries automatically filter by organization_id to ensure tenant isolation.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.organization import Area
from app.core.multi_tenancy import apply_organization_filter, MultiTenancyError


class AreaRepository:
    """Repository for Area model database operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, area_id: int, organization_id: int) -> Optional[Area]:
        """
        Get area by ID within organization.
        
        Args:
            db: Database session
            area_id: Area ID
            organization_id: Organization ID (for tenant isolation)
            
        Returns:
            Area object if found, None otherwise
        """
        query = db.query(Area).filter(
            Area.id == area_id,
            Area.organization_id == organization_id
        )
        return query.first()
    
    @staticmethod
    def get_all(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Area]:
        """
        Get all areas for an organization with pagination.
        
        Args:
            db: Database session
            organization_id: Organization ID (for tenant isolation)
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of Area objects
        """
        return db.query(Area).filter(
            Area.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(db: Session, organization_id: int) -> int:
        """
        Get count of areas in organization.
        
        Args:
            db: Database session
            organization_id: Organization ID
            
        Returns:
            Number of areas
        """
        return db.query(Area).filter(
            Area.organization_id == organization_id
        ).count()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        name: str,
        description: Optional[str] = None
    ) -> Area:
        """
        Create a new area in an organization.
        
        Args:
            db: Database session
            organization_id: Organization ID
            name: Area name
            description: Area description (optional)
            
        Returns:
            Created Area object
        """
        area = Area(
            organization_id=organization_id,
            name=name,
            description=description
        )
        db.add(area)
        db.commit()
        db.refresh(area)
        return area
    
    @staticmethod
    def update(
        db: Session,
        area_id: int,
        organization_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Optional[Area]:
        """
        Update an area within an organization.
        
        Args:
            db: Database session
            area_id: Area ID
            organization_id: Organization ID (for tenant isolation)
            name: New name (optional)
            description: New description (optional)
            
        Returns:
            Updated Area object or None if not found
        """
        area = AreaRepository.get_by_id(db, area_id, organization_id)
        
        if not area:
            return None
        
        if name is not None:
            area.name = name
        if description is not None:
            area.description = description
        
        db.commit()
        db.refresh(area)
        return area
    
    @staticmethod
    def delete(db: Session, area_id: int, organization_id: int) -> bool:
        """
        Delete an area from an organization.
        
        Args:
            db: Database session
            area_id: Area ID
            organization_id: Organization ID (for tenant isolation)
            
        Returns:
            True if deleted, False if not found
        """
        area = AreaRepository.get_by_id(db, area_id, organization_id)
        
        if not area:
            return False
        
        db.delete(area)
        db.commit()
        return True
    
    @staticmethod
    def check_name_exists(
        db: Session,
        organization_id: int,
        name: str,
        exclude_area_id: Optional[int] = None
    ) -> bool:
        """
        Check if area name exists in organization.
        
        Args:
            db: Database session
            organization_id: Organization ID
            name: Area name to check
            exclude_area_id: Area ID to exclude (for updates)
            
        Returns:
            True if name exists, False otherwise
        """
        query = db.query(Area).filter(
            Area.organization_id == organization_id,
            Area.name == name
        )
        
        if exclude_area_id:
            query = query.filter(Area.id != exclude_area_id)
        
        return query.first() is not None


class DepartmentRepository:
    """Repository for Department model database operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, department_id: int, organization_id: int) -> Optional:
        """Get department by ID within organization."""
        from app.models.organization import Department
        return db.query(Department).filter(
            Department.id == department_id,
            Department.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List:
        """Get all departments for an organization."""
        from app.models.organization import Department
        return db.query(Department).filter(
            Department.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        area_id: int,
        name: str,
        description: Optional[str] = None
    ):
        """Create a new department in an organization."""
        from app.models.organization import Department
        from app.core.multi_tenancy import validate_parent_child_organization
        
        # Validate area belongs to same organization
        area = db.query(Area).filter(
            Area.id == area_id,
            Area.organization_id == organization_id
        ).first()
        
        if not area:
            raise MultiTenancyError(f"Area {area_id} not found in organization {organization_id}")
        
        department = Department(
            organization_id=organization_id,
            area_id=area_id,
            name=name,
            description=description
        )
        db.add(department)
        db.commit()
        db.refresh(department)
        return department
    
    @staticmethod
    def delete(db: Session, department_id: int, organization_id: int) -> bool:
        """Delete a department from an organization."""
        from app.models.organization import Department
        dept = DepartmentRepository.get_by_id(db, department_id, organization_id)
        
        if not dept:
            return False
        
        db.delete(dept)
        db.commit()
        return True


class SectionRepository:
    """Repository for Section model database operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, section_id: int, organization_id: int) -> Optional:
        """Get section by ID within organization."""
        from app.models.organization import Section
        return db.query(Section).filter(
            Section.id == section_id,
            Section.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List:
        """Get all sections for an organization."""
        from app.models.organization import Section
        return db.query(Section).filter(
            Section.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        department_id: int,
        name: str,
        description: Optional[str] = None
    ):
        """Create a new section in an organization."""
        from app.models.organization import Section, Department
        
        # Validate department belongs to same organization
        dept = db.query(Department).filter(
            Department.id == department_id,
            Department.organization_id == organization_id
        ).first()
        
        if not dept:
            raise MultiTenancyError(f"Department {department_id} not found in organization {organization_id}")
        
        section = Section(
            organization_id=organization_id,
            department_id=department_id,
            name=name,
            description=description
        )
        db.add(section)
        db.commit()
        db.refresh(section)
        return section


class UnitRepository:
    """Repository for Unit model database operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, unit_id: int, organization_id: int) -> Optional:
        """Get unit by ID within organization."""
        from app.models.organization import Unit
        return db.query(Unit).filter(
            Unit.id == unit_id,
            Unit.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List:
        """Get all units for an organization."""
        from app.models.organization import Unit
        return db.query(Unit).filter(
            Unit.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        section_id: int,
        name: str,
        description: Optional[str] = None
    ):
        """Create a new unit in an organization."""
        from app.models.organization import Unit, Section
        
        # Validate section belongs to same organization
        section = db.query(Section).filter(
            Section.id == section_id,
            Section.organization_id == organization_id
        ).first()
        
        if not section:
            raise MultiTenancyError(f"Section {section_id} not found in organization {organization_id}")
        
        unit = Unit(
            organization_id=organization_id,
            section_id=section_id,
            name=name,
            description=description
        )
        db.add(unit)
        db.commit()
        db.refresh(unit)
        return unit
