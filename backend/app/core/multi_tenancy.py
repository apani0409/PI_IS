"""Multi-tenancy isolation utilities and helpers.

This module provides core functionality for enforcing multi-tenancy across the system.
All queries must filter by organization_id to ensure data isolation between organizations.

Multi-Tenancy Enforcement Levels:
1. Database Level: organization_id FK on all tenant tables
2. Repository Level: All queries filtered by organization_id
3. Service Level: Business logic enforces organization_id context
4. API Level: Current user's organization_id injected into requests
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.user import User


class MultiTenancyError(Exception):
    """Raised when multi-tenancy isolation is violated."""
    pass


class OrganizationContext:
    """Context information for the current user's organization."""
    
    def __init__(self, user_id: int, organization_id: int, role_id: int, is_admin: bool = False):
        """
        Initialize organization context.
        
        Args:
            user_id: Current user ID
            organization_id: User's organization ID
            role_id: User's role ID
            is_admin: Whether user is admin (can access all orgs if super-admin)
        """
        self.user_id = user_id
        self.organization_id = organization_id
        self.role_id = role_id
        self.is_admin = is_admin
    
    def __repr__(self) -> str:
        return f"<OrganizationContext(user_id={self.user_id}, organization_id={self.organization_id}, is_admin={self.is_admin})>"


class OrganizationIsolationHelper:
    """Helper functions for enforcing multi-tenancy isolation."""
    
    @staticmethod
    def get_organization_id_from_user(db: Session, user_id: int) -> Optional[int]:
        """
        Get organization_id for a user.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Organization ID or None if user not found
            
        Raises:
            MultiTenancyError: If user has invalid organization_id
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return None
        
        if not user.organization_id:
            raise MultiTenancyError(f"User {user_id} has no organization_id assigned")
        
        return user.organization_id
    
    @staticmethod
    def verify_organization_access(
        db: Session,
        user_id: int,
        organization_id: int,
        allow_cross_org_for_admin: bool = False
    ) -> bool:
        """
        Verify if user can access a specific organization.
        
        Args:
            db: Database session
            user_id: User ID to check
            organization_id: Organization to access
            allow_cross_org_for_admin: If True, admins can access any org (super-admin mode)
            
        Returns:
            True if access allowed, False otherwise
            
        Raises:
            MultiTenancyError: If organization access is denied
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            raise MultiTenancyError(f"User {user_id} not found")
        
        # If user's organization differs from requested organization
        if user.organization_id != organization_id:
            # Only allow if user is admin and cross-org access is permitted
            if allow_cross_org_for_admin and user.role_id and user.role.name == "admin":
                return True
            
            raise MultiTenancyError(
                f"User {user_id} (org {user.organization_id}) cannot access organization {organization_id}"
            )
        
        return True
    
    @staticmethod
    def validate_entity_organization(
        db: Session,
        entity: any,
        expected_organization_id: int,
        entity_type: str = "entity"
    ) -> bool:
        """
        Validate that an entity belongs to the expected organization.
        
        Args:
            db: Database session (provided for consistency)
            entity: Entity to validate (must have organization_id attribute)
            expected_organization_id: Expected organization_id
            entity_type: Name of entity type for error messages
            
        Returns:
            True if entity belongs to organization
            
        Raises:
            MultiTenancyError: If entity belongs to different organization
        """
        if not hasattr(entity, 'organization_id'):
            raise MultiTenancyError(f"{entity_type} does not have organization_id attribute")
        
        if entity.organization_id != expected_organization_id:
            raise MultiTenancyError(
                f"{entity_type} (id={entity.id}, org_id={entity.organization_id}) "
                f"does not belong to organization {expected_organization_id}"
            )
        
        return True
    
    @staticmethod
    def validate_cross_org_references(
        db: Session,
        parent_organization_id: int,
        child_entity: any,
        child_entity_name: str = "entity"
    ) -> bool:
        """
        Validate that a child entity belongs to the same organization as parent.
        
        Prevents linking entities from different organizations.
        
        Args:
            db: Database session (provided for consistency)
            parent_organization_id: Parent entity's organization_id
            child_entity: Child entity to validate
            child_entity_name: Name of child entity for error messages
            
        Returns:
            True if both belong to same organization
            
        Raises:
            MultiTenancyError: If entities belong to different organizations
        """
        if not hasattr(child_entity, 'organization_id'):
            raise MultiTenancyError(
                f"{child_entity_name} does not have organization_id attribute"
            )
        
        if child_entity.organization_id != parent_organization_id:
            raise MultiTenancyError(
                f"Cannot link {child_entity_name} (org_id={child_entity.organization_id}) "
                f"to parent entity in organization {parent_organization_id}. "
                f"Entities must belong to the same organization."
            )
        
        return True


# Query filter utilities for common multi-tenancy filters

def apply_organization_filter(query, model_class, organization_id: int):
    """
    Apply organization_id filter to a SQLAlchemy query.
    
    Args:
        query: SQLAlchemy query object
        model_class: Model class to filter
        organization_id: Organization ID to filter by
        
    Returns:
        Filtered query
        
    Raises:
        MultiTenancyError: If model doesn't have organization_id column
    """
    if not hasattr(model_class, 'organization_id'):
        raise MultiTenancyError(f"{model_class.__name__} does not have organization_id column")
    
    return query.filter(model_class.organization_id == organization_id)


def apply_user_organization_filter(query, model_class, user_id: int, db: Session):
    """
    Apply organization filter based on user's organization.
    
    Args:
        query: SQLAlchemy query object
        model_class: Model class to filter
        user_id: User ID (to get their organization)
        db: Database session
        
    Returns:
        Filtered query
        
    Raises:
        MultiTenancyError: If user not found or invalid organization
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise MultiTenancyError(f"User {user_id} not found")
    
    if not user.organization_id:
        raise MultiTenancyError(f"User {user_id} has no organization_id assigned")
    
    return apply_organization_filter(query, model_class, user.organization_id)


# Relationship validation helpers

def validate_parent_child_organization(
    parent_entity,
    child_entity,
    parent_name: str = "parent",
    child_name: str = "child"
) -> bool:
    """
    Validate parent and child are in same organization.
    
    Args:
        parent_entity: Parent entity with organization_id
        child_entity: Child entity with organization_id
        parent_name: Name for error messages
        child_name: Name for error messages
        
    Returns:
        True if both in same organization
        
    Raises:
        MultiTenancyError: If in different organizations
    """
    if parent_entity.organization_id != child_entity.organization_id:
        raise MultiTenancyError(
            f"Cannot link {child_name} (org_id={child_entity.organization_id}) "
            f"to {parent_name} (org_id={parent_entity.organization_id}). "
            f"Cross-organization relationships are not allowed."
        )
    
    return True
