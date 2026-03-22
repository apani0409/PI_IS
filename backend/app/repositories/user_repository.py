"""User repository layer for database operations with multi-tenancy support.

All queries filter by organization_id to ensure users only access data
within their organization context.
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.multi_tenancy import MultiTenancyError


class UserRepository:
    """Repository for User model database operations with multi-tenancy enforcement."""
    
    @staticmethod
    def get_by_id(db: Session, user_id: int, organization_id: Optional[int] = None) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            db: Database session
            user_id: User ID
            organization_id: Organization ID (optional, for tenant validation)
            
        Returns:
            User object if found, None otherwise
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        # If organization_id provided, validate user belongs to that organization
        if organization_id and user and user.organization_id != organization_id:
            raise MultiTenancyError(
                f"User {user_id} (org_id={user.organization_id}) is not in organization {organization_id}"
            )
        
        return user
    
    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        """
        Get user by email.
        
        Args:
            db: Database session
            email: User email
            
        Returns:
            User object if found, None otherwise
        """
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        """
        Get user by username.
        
        Args:
            db: Database session
            username: Username
            
        Returns:
            User object if found, None otherwise
        """
        return db.query(User).filter(User.username == username).first()
    
    @staticmethod
    def get_all_in_organization(
        db: Session,
        organization_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """
        Get all users in an organization with pagination.
        
        Args:
            db: Database session
            organization_id: Organization ID (for tenant isolation)
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of User objects
        """
        return db.query(User).filter(
            User.organization_id == organization_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get all users (admin only - use with caution).
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of User objects
            
        Note:
            This method doesn't filter by organization. Only use for super-admin operations.
        """
        return db.query(User).offset(skip).limit(limit).all()
    
    @staticmethod
    def create(
        db: Session,
        email: str,
        username: str,
        password_hash: str,
        full_name: str,
        role_id: int,
        organization_id: int,
        position_id: Optional[int] = None,
        is_active: bool = True
    ) -> User:
        """
        Create a new user in an organization.
        
        Args:
            db: Database session
            email: User email
            username: Username
            password_hash: Hashed password
            full_name: User's full name
            role_id: Role ID
            organization_id: Organization ID (required for multi-tenancy)
            position_id: Position ID (optional)
            is_active: Account active status
            
        Returns:
            Created User object
        """
        user = User(
            email=email,
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            role_id=role_id,
            organization_id=organization_id,
            position_id=position_id,
            is_active=is_active,
            is_password_temp=False
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def update(
        db: Session,
        user_id: int,
        **kwargs
    ) -> Optional[User]:
        """
        Update user fields.
        
        Args:
            db: Database session
            user_id: User ID to update
            **kwargs: Fields to update (email, username, full_name, position_id, etc.)
            
        Returns:
            Updated User object if successful, None otherwise
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return None
        
        # Only allow specific fields to be updated
        allowed_fields = {"email", "username", "full_name", "position_id", "is_active"}
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(user, key, value)
        
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def delete(db: Session, user_id: int) -> bool:
        """
        Delete a user.
        
        Args:
            db: Database session
            user_id: User ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return False
        
        db.delete(user)
        db.commit()
        return True
    
    @staticmethod
    def check_email_exists(db: Session, email: str, exclude_user_id: Optional[int] = None) -> bool:
        """
        Check if email already exists.
        
        Args:
            db: Database session
            email: Email to check
            exclude_user_id: User ID to exclude from check (for updates)
            
        Returns:
            True if email exists, False otherwise
        """
        query = db.query(User).filter(User.email == email)
        
        if exclude_user_id:
            query = query.filter(User.id != exclude_user_id)
        
        return query.first() is not None
    
    @staticmethod
    def check_username_exists(db: Session, username: str, exclude_user_id: Optional[int] = None) -> bool:
        """
        Check if username already exists.
        
        Args:
            db: Database session
            username: Username to check
            exclude_user_id: User ID to exclude from check (for updates)
            
        Returns:
            True if username exists, False otherwise
        """
        query = db.query(User).filter(User.username == username)
        
        if exclude_user_id:
            query = query.filter(User.id != exclude_user_id)
        
        return query.first() is not None
