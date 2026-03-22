"""User service layer for business logic with multi-tenancy support.

All user operations are organization-aware and enforce tenant isolation.
Users can only be created within an organization context.
"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.models.user import User, Role
from app.core.security import hash_password
from app.core.multi_tenancy import MultiTenancyError


class UserService:
    """Service for user-related business logic with multi-tenancy enforcement."""
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int, organization_id: Optional[int] = None) -> Optional[dict]:
        """
        Get user by ID with role information.
        
        Args:
            db: Database session
            user_id: User ID
            organization_id: Organization ID (optional, for tenant validation)
            
        Returns:
            User data dict if found, None otherwise
            
        Raises:
            MultiTenancyError: If organization_id provided and user belongs to different organization
        """
        try:
            user = UserRepository.get_by_id(db, user_id, organization_id)
        except MultiTenancyError:
            return None
        
        if not user:
            return None
        
        role = db.query(Role).filter(Role.id == user.role_id).first()
        
        return {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "full_name": user.full_name,
            "is_active": user.is_active,
            "role_id": user.role_id,
            "role_name": role.name if role else "unknown",
            "position_id": user.position_id,
            "organization_id": user.organization_id,
            "created_at": user.created_at,
            "updated_at": user.updated_at
        }
    
    @staticmethod
    def get_all_users_in_organization(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[dict]:
        """
        Get all users in an organization with pagination.
        
        Args:
            db: Database session
            organization_id: Organization ID (for tenant isolation)
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of user data dicts
        """
        users = UserRepository.get_all_in_organization(db, organization_id, skip, limit)
        result = []
        
        for user in users:
            role = db.query(Role).filter(Role.id == user.role_id).first()
            result.append({
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "is_active": user.is_active,
                "role_id": user.role_id,
                "role_name": role.name if role else "unknown",
                "position_id": user.position_id,
                "organization_id": user.organization_id,
                "created_at": user.created_at,
                "updated_at": user.updated_at
            })
        
        return result
    
    @staticmethod
    def get_all_users(
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> List[dict]:
        """
        Get all users (super-admin only - use with caution).
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of user data dicts
            
        Note:
            This method doesn't filter by organization. Only use for super-admin operations.
        """
        users = UserRepository.get_all(db, skip, limit)
        result = []
        
        for user in users:
            role = db.query(Role).filter(Role.id == user.role_id).first()
            result.append({
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "is_active": user.is_active,
                "role_id": user.role_id,
                "role_name": role.name if role else "unknown",
                "position_id": user.position_id,
                "organization_id": user.organization_id,
                "created_at": user.created_at,
                "updated_at": user.updated_at
            })
        
        return result
    
    @staticmethod
    def create_user(
        db: Session,
        email: str,
        username: str,
        password: str,
        full_name: str,
        role_id: int,
        organization_id: int,
        position_id: Optional[int] = None,
        is_active: bool = True
    ) -> Tuple[Optional[dict], Optional[str]]:
        """
        Create a new user in an organization.
        
        Args:
            db: Database session
            email: User email
            username: Username
            password: User password (will be hashed)
            full_name: User's full name
            role_id: Role ID
            organization_id: Organization ID (required for multi-tenancy)
            position_id: Position ID (optional)
            is_active: Account active status
            
        Returns:
            Tuple of (created user data dict, error message if any)
        """
        # Check if email already exists
        if UserRepository.check_email_exists(db, email):
            return None, "Email already registered"
        
        # Check if username already exists
        if UserRepository.check_username_exists(db, username):
            return None, "Username already taken"
        
        try:
            # Hash password
            password_hash = hash_password(password)
            
            # Create user
            user = UserRepository.create(
                db,
                email,
                username,
                password_hash,
                full_name,
                role_id,
                organization_id,
                position_id,
                is_active
            )
            
            return {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "full_name": user.full_name,
                "organization_id": user.organization_id,
                "created_at": user.created_at
            }, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def update_user(
        db: Session,
        user_id: int,
        organization_id: int,
        email: Optional[str] = None,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
        position_id: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """
        Update user information within organization.
        
        Args:
            db: Database session
            user_id: User ID to update
            organization_id: Organization ID (for tenant isolation)
            email: New email (optional)
            username: New username (optional)
            full_name: New full name (optional)
            position_id: New position ID (optional)
            is_active: New active status (optional)
            
        Returns:
            Tuple of (updated user data dict, error message if any)
        """
        # Verify user belongs to organization
        user = UserRepository.get_by_id(db, user_id, organization_id)
        if not user:
            return None, "User not found in organization"
        
        # Check if email is already taken by another user
        if email:
            if UserRepository.check_email_exists(db, email, exclude_user_id=user_id):
                return None, "Email already in use by another user"
        
        # Check if username is already taken by another user
        if username:
            if UserRepository.check_username_exists(db, username, exclude_user_id=user_id):
                return None, "Username already taken by another user"
        
        # Prepare update data
        update_data = {}
        if email is not None:
            update_data["email"] = email
        if username is not None:
            update_data["username"] = username
        if full_name is not None:
            update_data["full_name"] = full_name
        if position_id is not None:
            update_data["position_id"] = position_id
        if is_active is not None:
            update_data["is_active"] = is_active
        
        # If no data to update, return current user
        if not update_data:
            return UserService.get_user_by_id(db, user_id, organization_id), None
        
        # Update user
        updated_user = UserRepository.update(db, user_id, **update_data)
        
        if not updated_user:
            return None, "User not found"
        
        return UserService.get_user_by_id(db, user_id, organization_id), None
    
    @staticmethod
    def delete_user(db: Session, user_id: int, organization_id: int) -> Tuple[bool, Optional[str]]:
        """
        Delete a user from organization.
        
        Args:
            db: Database session
            user_id: User ID to delete
            organization_id: Organization ID (for tenant isolation)
            
        Returns:
            Tuple of (success boolean, error message if any)
        """
        # Verify user belongs to organization
        user = UserRepository.get_by_id(db, user_id, organization_id)
        if not user:
            return False, "User not found in organization"
        
        success = UserRepository.delete(db, user_id)
        
        if not success:
            return False, "Failed to delete user"
        
        return True, None
    
    @staticmethod
    def get_organization_user_count(db: Session, organization_id: int) -> int:
        """
        Get total number of users in organization.
        
        Args:
            db: Database session
            organization_id: Organization ID
            
        Returns:
            Total user count in organization
        """
        return db.query(User).filter(User.organization_id == organization_id).count()
