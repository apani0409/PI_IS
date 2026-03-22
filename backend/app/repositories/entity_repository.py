"""Position and Function repositories with multi-tenancy support."""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.position import Position
from app.models.function import Function
from app.models.workload import Workload, RestTime
from app.core.multi_tenancy import MultiTenancyError


class PositionRepository:
    """Repository for Position model with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, position_id: int, organization_id: int) -> Optional[Position]:
        """Get position by ID within organization."""
        return db.query(Position).filter(
            Position.id == position_id,
            Position.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Position]:
        """Get all positions for an organization."""
        return db.query(Position).filter(
            Position.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_by_unit(
        db: Session,
        organization_id: int,
        unit_id: int
    ) -> List[Position]:
        """Get all positions in a unit within organization."""
        return db.query(Position).filter(
            Position.organization_id == organization_id,
            Position.unit_id == unit_id
        ).all()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        unit_id: int,
        position_type_id: int,
        name: str,
        description: Optional[str] = None
    ) -> Position:
        """Create a new position in an organization."""
        # Verify unit belongs to organization
        from app.models.organization import Unit
        unit = db.query(Unit).filter(
            Unit.id == unit_id,
            Unit.organization_id == organization_id
        ).first()
        
        if not unit:
            raise MultiTenancyError(f"Unit {unit_id} not found in organization {organization_id}")
        
        position = Position(
            organization_id=organization_id,
            unit_id=unit_id,
            position_type_id=position_type_id,
            name=name,
            description=description
        )
        db.add(position)
        db.commit()
        db.refresh(position)
        return position
    
    @staticmethod
    def delete(db: Session, position_id: int, organization_id: int) -> bool:
        """Delete a position from an organization."""
        position = PositionRepository.get_by_id(db, position_id, organization_id)
        
        if not position:
            return False
        
        db.delete(position)
        db.commit()
        return True


class FunctionRepository:
    """Repository for Function model with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, function_id: int, organization_id: int) -> Optional[Function]:
        """Get function by ID within organization."""
        return db.query(Function).filter(
            Function.id == function_id,
            Function.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Function]:
        """Get all functions for an organization."""
        return db.query(Function).filter(
            Function.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_by_name(db: Session, organization_id: int, name: str) -> Optional[Function]:
        """Get function by name within organization."""
        return db.query(Function).filter(
            Function.organization_id == organization_id,
            Function.name == name
        ).first()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        name: str,
        function_type_id: int,
        frequency_id: int,
        description: Optional[str] = None
    ) -> Function:
        """Create a new function in an organization."""
        function = Function(
            organization_id=organization_id,
            name=name,
            function_type_id=function_type_id,
            frequency_id=frequency_id,
            description=description
        )
        db.add(function)
        db.commit()
        db.refresh(function)
        return function
    
    @staticmethod
    def check_name_exists(
        db: Session,
        organization_id: int,
        name: str,
        exclude_function_id: Optional[int] = None
    ) -> bool:
        """Check if function name exists in organization."""
        query = db.query(Function).filter(
            Function.organization_id == organization_id,
            Function.name == name
        )
        
        if exclude_function_id:
            query = query.filter(Function.id != exclude_function_id)
        
        return query.first() is not None


class WorkloadRepository:
    """Repository for Workload model with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, workload_id: int, organization_id: int) -> Optional[Workload]:
        """Get workload by ID within organization."""
        return db.query(Workload).filter(
            Workload.id == workload_id,
            Workload.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_user_workloads(
        db: Session,
        organization_id: int,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Workload]:
        """Get all workloads for a user within organization."""
        from app.models.user import User
        
        # Verify user belongs to organization
        user = db.query(User).filter(
            User.id == user_id,
            User.organization_id == organization_id
        ).first()
        
        if not user:
            raise MultiTenancyError(f"User {user_id} not found in organization {organization_id}")
        
        return db.query(Workload).filter(
            Workload.organization_id == organization_id,
            Workload.user_id == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        user_id: int,
        function_id: int,
        status_id: int,
        week_date,
        normal_hours: float = 0.0,
        extra_hours: float = 0.0,
        justification: Optional[str] = None,
        manager_aware: Optional[str] = None
    ) -> Workload:
        """Create a new workload record in an organization."""
        from app.models.user import User
        
        # Verify user and function belong to organization
        user = db.query(User).filter(
            User.id == user_id,
            User.organization_id == organization_id
        ).first()
        
        if not user:
            raise MultiTenancyError(f"User {user_id} not found in organization {organization_id}")
        
        function = db.query(Function).filter(
            Function.id == function_id,
            Function.organization_id == organization_id
        ).first()
        
        if not function:
            raise MultiTenancyError(f"Function {function_id} not found in organization {organization_id}")
        
        workload = Workload(
            organization_id=organization_id,
            user_id=user_id,
            function_id=function_id,
            status_id=status_id,
            week_date=week_date,
            normal_hours=normal_hours,
            extra_hours=extra_hours,
            justification=justification,
            manager_aware=manager_aware
        )
        db.add(workload)
        db.commit()
        db.refresh(workload)
        return workload
    
    @staticmethod
    def delete(db: Session, workload_id: int, organization_id: int) -> bool:
        """Delete a workload from an organization."""
        workload = WorkloadRepository.get_by_id(db, workload_id, organization_id)
        
        if not workload:
            return False
        
        db.delete(workload)
        db.commit()
        return True


class RestTimeRepository:
    """Repository for RestTime model with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, rest_time_id: int, organization_id: int) -> Optional[RestTime]:
        """Get rest time record by ID within organization."""
        return db.query(RestTime).filter(
            RestTime.id == rest_time_id,
            RestTime.organization_id == organization_id
        ).first()
    
    @staticmethod
    def get_user_rest_times(
        db: Session,
        organization_id: int,
        user_id: int
    ) -> List[RestTime]:
        """Get all rest time records for a user within organization."""
        from app.models.user import User
        
        # Verify user belongs to organization
        user = db.query(User).filter(
            User.id == user_id,
            User.organization_id == organization_id
        ).first()
        
        if not user:
            raise MultiTenancyError(f"User {user_id} not found in organization {organization_id}")
        
        return db.query(RestTime).filter(
            RestTime.organization_id == organization_id,
            RestTime.user_id == user_id
        ).all()
    
    @staticmethod
    def create(
        db: Session,
        organization_id: int,
        user_id: int,
        week_date,
        coffee_hours: float = 0.0,
        lunch_hours: float = 0.0,
        permission_hours: float = 0.0
    ) -> RestTime:
        """Create a new rest time record in an organization."""
        from app.models.user import User
        
        # Verify user belongs to organization
        user = db.query(User).filter(
            User.id == user_id,
            User.organization_id == organization_id
        ).first()
        
        if not user:
            raise MultiTenancyError(f"User {user_id} not found in organization {organization_id}")
        
        rest_time = RestTime(
            organization_id=organization_id,
            user_id=user_id,
            week_date=week_date,
            coffee_hours=coffee_hours,
            lunch_hours=lunch_hours,
            permission_hours=permission_hours
        )
        db.add(rest_time)
        db.commit()
        db.refresh(rest_time)
        return rest_time
