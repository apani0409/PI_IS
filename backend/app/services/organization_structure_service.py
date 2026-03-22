"""Organization structure services with multi-tenancy enforcement.

Services handle business logic while maintaining organization isolation.
All methods require organization_id context to prevent cross-tenant access.
"""

from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.repositories.organization_structure_repository import (
    AreaRepository,
    DepartmentRepository,
    SectionRepository,
    UnitRepository
)
from app.repositories.entity_repository import PositionRepository, FunctionRepository
from app.core.multi_tenancy import MultiTenancyError


class AreaService:
    """Service for area operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_area(db: Session, area_id: int, organization_id: int) -> Optional[dict]:
        """Get area by ID within organization."""
        area = AreaRepository.get_by_id(db, area_id, organization_id)
        
        if not area:
            return None
        
        return {
            "id": area.id,
            "organization_id": area.organization_id,
            "name": area.name,
            "description": area.description,
            "created_at": area.created_at,
            "updated_at": area.updated_at
        }
    
    @staticmethod
    def get_all_areas(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[dict], int]:
        """Get all areas for organization."""
        areas = AreaRepository.get_all(db, organization_id, skip, limit)
        total = AreaRepository.get_count(db, organization_id)
        
        result = []
        for area in areas:
            result.append({
                "id": area.id,
                "name": area.name,
                "description": area.description
            })
        
        return result, total
    
    @staticmethod
    def create_area(
        db: Session,
        organization_id: int,
        name: str,
        description: Optional[str] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Create new area in organization."""
        # Check for duplicate
        if AreaRepository.check_name_exists(db, organization_id, name):
            return None, f"Area with name '{name}' already exists in organization"
        
        try:
            area = AreaRepository.create(db, organization_id, name, description)
            return {
                "id": area.id,
                "organization_id": area.organization_id,
                "name": area.name,
                "description": area.description,
                "created_at": area.created_at
            }, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def update_area(
        db: Session,
        area_id: int,
        organization_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Update area in organization."""
        # Check if new name already exists (excluding current area)
        if name and AreaRepository.check_name_exists(db, organization_id, name, exclude_area_id=area_id):
            return None, f"Area with name '{name}' already exists in organization"
        
        try:
            area = AreaRepository.update(db, area_id, organization_id, name, description)
            if not area:
                return None, "Area not found"
            
            return {
                "id": area.id,
                "organization_id": area.organization_id,
                "name": area.name,
                "description": area.description,
                "updated_at": area.updated_at
            }, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def delete_area(db: Session, area_id: int, organization_id: int) -> Tuple[bool, Optional[str]]:
        """Delete area from organization."""
        try:
            success = AreaRepository.delete(db, area_id, organization_id)
            if not success:
                return False, "Area not found"
            return True, None
        except Exception as e:
            return False, str(e)


class PositionService:
    """Service for position operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_position(db: Session, position_id: int, organization_id: int) -> Optional[dict]:
        """Get position by ID within organization."""
        position = PositionRepository.get_by_id(db, position_id, organization_id)
        
        if not position:
            return None
        
        return {
            "id": position.id,
            "organization_id": position.organization_id,
            "unit_id": position.unit_id,
            "position_type_id": position.position_type_id,
            "name": position.name,
            "description": position.description,
            "created_at": position.created_at,
            "updated_at": position.updated_at
        }
    
    @staticmethod
    def get_positions_in_unit(
        db: Session,
        organization_id: int,
        unit_id: int
    ) -> List[dict]:
        """Get all positions in a unit within organization."""
        positions = PositionRepository.get_by_unit(db, organization_id, unit_id)
        
        result = []
        for position in positions:
            result.append({
                "id": position.id,
                "name": position.name,
                "position_type_id": position.position_type_id,
                "description": position.description
            })
        
        return result
    
    @staticmethod
    def create_position(
        db: Session,
        organization_id: int,
        unit_id: int,
        position_type_id: int,
        name: str,
        description: Optional[str] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Create new position in organization."""
        try:
            position = PositionRepository.create(
                db,
                organization_id,
                unit_id,
                position_type_id,
                name,
                description
            )
            return {
                "id": position.id,
                "organization_id": position.organization_id,
                "unit_id": position.unit_id,
                "name": position.name,
                "created_at": position.created_at
            }, None
        except MultiTenancyError as e:
            return None, str(e)
        except Exception as e:
            return None, str(e)


class FunctionService:
    """Service for function operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_function(db: Session, function_id: int, organization_id: int) -> Optional[dict]:
        """Get function by ID within organization."""
        function = FunctionRepository.get_by_id(db, function_id, organization_id)
        
        if not function:
            return None
        
        return {
            "id": function.id,
            "organization_id": function.organization_id,
            "name": function.name,
            "description": function.description,
            "function_type_id": function.function_type_id,
            "frequency_id": function.frequency_id,
            "created_at": function.created_at,
            "updated_at": function.updated_at
        }
    
    @staticmethod
    def get_all_functions(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[dict], int]:
        """Get all functions for organization."""
        functions = FunctionRepository.get_all(db, organization_id, skip, limit)
        
        result = []
        for func in functions:
            result.append({
                "id": func.id,
                "name": func.name,
                "description": func.description,
                "function_type_id": func.function_type_id,
                "frequency_id": func.frequency_id
            })
        
        return result, len(result)
    
    @staticmethod
    def create_function(
        db: Session,
        organization_id: int,
        name: str,
        function_type_id: int,
        frequency_id: int,
        description: Optional[str] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Create new function in organization."""
        # Check for duplicate name
        if FunctionRepository.check_name_exists(db, organization_id, name):
            return None, f"Function with name '{name}' already exists in organization"
        
        try:
            function = FunctionRepository.create(
                db,
                organization_id,
                name,
                function_type_id,
                frequency_id,
                description
            )
            return {
                "id": function.id,
                "organization_id": function.organization_id,
                "name": function.name,
                "created_at": function.created_at
            }, None
        except Exception as e:
            return None, str(e)
