"""Workload service with multi-tenancy enforcement.

Handles workload and rest time operations with automatic organization isolation.
"""

from typing import Optional, List, Tuple
from datetime import date
from sqlalchemy.orm import Session
from app.repositories.entity_repository import WorkloadRepository, RestTimeRepository
from app.core.multi_tenancy import MultiTenancyError


class WorkloadService:
    """Service for workload operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_user_workloads(
        db: Session,
        organization_id: int,
        user_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> Tuple[List[dict], Optional[str]]:
        """Get all workloads for a user within their organization."""
        try:
            workloads = WorkloadRepository.get_user_workloads(
                db,
                organization_id,
                user_id,
                skip,
                limit
            )
            
            result = []
            for workload in workloads:
                result.append({
                    "id": workload.id,
                    "organization_id": workload.organization_id,
                    "user_id": workload.user_id,
                    "function_id": workload.function_id,
                    "status_id": workload.status_id,
                    "week_date": workload.week_date,
                    "normal_hours": workload.normal_hours,
                    "extra_hours": workload.extra_hours,
                    "justification": workload.justification,
                    "created_at": workload.created_at,
                    "updated_at": workload.updated_at
                })
            
            return result, None
        except MultiTenancyError as e:
            return [], str(e)
    
    @staticmethod
    def create_workload(
        db: Session,
        organization_id: int,
        user_id: int,
        function_id: int,
        status_id: int,
        week_date: date,
        normal_hours: float = 0.0,
        extra_hours: float = 0.0,
        justification: Optional[str] = None,
        manager_aware: Optional[str] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Create new workload record within organization."""
        try:
            workload = WorkloadRepository.create(
                db,
                organization_id,
                user_id,
                function_id,
                status_id,
                week_date,
                normal_hours,
                extra_hours,
                justification,
                manager_aware
            )
            
            return {
                "id": workload.id,
                "organization_id": workload.organization_id,
                "user_id": workload.user_id,
                "function_id": workload.function_id,
                "week_date": workload.week_date,
                "normal_hours": workload.normal_hours,
                "extra_hours": workload.extra_hours,
                "created_at": workload.created_at
            }, None
        except MultiTenancyError as e:
            return None, str(e)
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def delete_workload(
        db: Session,
        workload_id: int,
        organization_id: int
    ) -> Tuple[bool, Optional[str]]:
        """Delete workload from organization."""
        try:
            success = WorkloadRepository.delete(db, workload_id, organization_id)
            if not success:
                return False, "Workload not found"
            return True, None
        except Exception as e:
            return False, str(e)


class RestTimeService:
    """Service for rest time operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_user_rest_times(
        db: Session,
        organization_id: int,
        user_id: int
    ) -> Tuple[List[dict], Optional[str]]:
        """Get all rest time records for a user within their organization."""
        try:
            rest_times = RestTimeRepository.get_user_rest_times(
                db,
                organization_id,
                user_id
            )
            
            result = []
            for rest_time in rest_times:
                result.append({
                    "id": rest_time.id,
                    "organization_id": rest_time.organization_id,
                    "user_id": rest_time.user_id,
                    "week_date": rest_time.week_date,
                    "coffee_hours": rest_time.coffee_hours,
                    "lunch_hours": rest_time.lunch_hours,
                    "permission_hours": rest_time.permission_hours,
                    "created_at": rest_time.created_at,
                    "updated_at": rest_time.updated_at
                })
            
            return result, None
        except MultiTenancyError as e:
            return [], str(e)
    
    @staticmethod
    def create_rest_time(
        db: Session,
        organization_id: int,
        user_id: int,
        week_date: date,
        coffee_hours: float = 0.0,
        lunch_hours: float = 0.0,
        permission_hours: float = 0.0
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Create new rest time record within organization."""
        try:
            rest_time = RestTimeRepository.create(
                db,
                organization_id,
                user_id,
                week_date,
                coffee_hours,
                lunch_hours,
                permission_hours
            )
            
            return {
                "id": rest_time.id,
                "organization_id": rest_time.organization_id,
                "user_id": rest_time.user_id,
                "week_date": rest_time.week_date,
                "coffee_hours": rest_time.coffee_hours,
                "lunch_hours": rest_time.lunch_hours,
                "permission_hours": rest_time.permission_hours,
                "created_at": rest_time.created_at
            }, None
        except MultiTenancyError as e:
            return None, str(e)
        except Exception as e:
            return None, str(e)
