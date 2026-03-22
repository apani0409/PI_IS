"""User service layer for business logic."""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.repositories.user_repository import UserRepository
from app.models.user import User, Role
from app.core.security import hash_password


class UserService:
    """Service for user-related business logic."""
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[dict]:
        """
        Get user by ID with role information.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            User data dict if found, None otherwise
        """
        user = UserRepository.get_by_id(db, user_id)
        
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
            "created_at": user.created_at,
            "updated_at": user.updated_at
        }
    
    @staticmethod
    def get_all_users(
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> List[dict]:
        """
        Get all users with pagination.
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of user data dicts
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
                "created_at": user.created_at,
                "updated_at": user.updated_at
            })
        
        return result
    
    @staticmethod
    def update_user(
        db: Session,
        user_id: int,
        email: Optional[str] = None,
        username: Optional[str] = None,
        full_name: Optional[str] = None,
        position_id: Optional[int] = None,
        is_active: Optional[bool] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """
        Update user information.
        
        Args:
            db: Database session
            user_id: User ID to update
            email: New email (optional)
            username: New username (optional)
            full_name: New full name (optional)
            position_id: New position ID (optional)
            is_active: New active status (optional)
            
        Returns:
            Tuple of (updated user data dict, error message if any)
        """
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
            return UserService.get_user_by_id(db, user_id), None
        
        # Update user
        updated_user = UserRepository.update(db, user_id, **update_data)
        
        if not updated_user:
            return None, "User not found"
        
        return UserService.get_user_by_id(db, user_id), None
    
    @staticmethod
    def delete_user(db: Session, user_id: int) -> Tuple[bool, Optional[str]]:
        """
        Delete a user.
        
        Args:
            db: Database session
            user_id: User ID to delete
            
        Returns:
            Tuple of (success boolean, error message if any)
        """
        success = UserRepository.delete(db, user_id)
        
        if not success:
            return False, "User not found"
        
        return True, None
    
    @staticmethod
    def get_user_count(db: Session) -> int:
        """
        Get total number of users.
        
        Args:
            db: Database session
            
        Returns:
            Total user count
        """
        return db.query(User).count()
