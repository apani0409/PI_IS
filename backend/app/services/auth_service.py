"""Authentication service layer."""
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User, Role
from app.schemas.auth import TokenData, UserLoginResponse


class AuthService:
    """Authentication service handling login, registration, and user verification."""
    
    @staticmethod
    def authenticate_user(
        db: Session,
        email: str,
        password: str
    ) -> Optional[UserLoginResponse]:
        """
        Authenticate user by email and password.
        
        Args:
            db: Database session
            email: User email
            password: Plain text password
            
        Returns:
            UserLoginResponse if authentication successful, None otherwise
        """
        # Query user by email with role relationship
        user = db.query(User).filter(User.email == email).first()
        
        if not user or not verify_password(password, user.password_hash):
            return None
        
        if not user.is_active:
            return None
        
        # Fetch role information
        role = db.query(Role).filter(Role.id == user.role_id).first()
        
        return UserLoginResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            is_active=user.is_active,
            role_id=user.role_id
        )
    
    @staticmethod
    def register_user(
        db: Session,
        email: str,
        password: str,
        username: str,
        full_name: str,
        role_name: str = "user",
        position_id: int = 1,
        current_user: Optional[dict] = None
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Register a new user.
        
        Args:
            db: Database session
            email: User email (must be unique)
            password: Plain text password (must be 8+ chars)
            username: Username (must be unique)
            full_name: User's full name
            role_name: Role name (default: "user", admin creation requires admin user)
            position_id: Default position ID (defaults to 1)
            current_user: Current authenticated user (for admin-only operations)
            
        Returns:
            Tuple of (User object if successful, error message if failed)
            
        Raises:
            None - returns error message instead
        """
        # Validate password strength
        if len(password) < 8:
            return None, "Password must be at least 8 characters long"
        
        if not any(c.isalpha() for c in password):
            return None, "Password must contain at least one letter"
        
        if not any(c.isdigit() for c in password):
            return None, "Password must contain at least one number"
        
        # Check if email already exists
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            return None, "Email already registered"
        
        # Check if username already exists
        existing_username = db.query(User).filter(User.username == username).first()
        if existing_username:
            return None, "Username already taken"
        
        # Check if role is admin - only admins can create admin users
        if role_name.lower() == "admin":
            if not current_user or current_user.get("role_name") != "admin":
                return None, "Only administrators can create admin users"
        
        # Get role by name
        role = db.query(Role).filter(Role.name == role_name.lower()).first()
        if not role:
            # Default to "user" role if specified role doesn't exist
            role = db.query(Role).filter(Role.name == "user").first()
            if not role:
                return None, "Default role not found in system"
        
        # Create new user
        try:
            new_user = User(
                email=email,
                username=username,
                full_name=full_name,
                password_hash=hash_password(password),
                role_id=role.id,
                position_id=position_id,
                is_active=True,
                is_password_temp=False
            )
            
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            
            return new_user, None
        except Exception as e:
            db.rollback()
            return None, f"Error creating user: {str(e)}"
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[dict]:
        """
        Get user by ID with role information.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            User data with role if found, None otherwise
        """
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user or not user.is_active:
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
            "position_id": user.position_id
        }
    
    @staticmethod
    def create_token_data(user_id: int, email: str, role_id: int, role_name: str, organization_id: int = 1) -> TokenData:
        """
        Create token payload data.
        
        Args:
            user_id: User ID
            email: User email
            role_id: Role ID
            role_name: Role name
            organization_id: Organization ID (for multi-tenancy)
            
        Returns:
            TokenData for JWT encoding
        """
        return TokenData(
            user_id=user_id,
            email=email,
            role_id=role_id,
            role_name=role_name
        )
