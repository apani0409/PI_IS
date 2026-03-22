"""Authentication API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user, create_access_token
from app.schemas.auth import (
    LoginRequest, TokenResponse, UserTokenResponse, CurrentUserResponse,
    RegisterRequest, RegisterResponse
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="User Login",
    description="Authenticate user with email and password, return JWT access token",
)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """
    Login endpoint.
    
    Authenticate user by email and password. Returns JWT access token if successful.
    
    Args:
        login_data: Login request containing email and password
        db: Database session
        
    Returns:
        TokenResponse with access_token, token_type, and user info
        
    Raises:
        HTTPException: 401 if credentials are invalid
    """
    # Authenticate user
    user = AuthService.authenticate_user(
        db=db,
        email=login_data.email,
        password=login_data.password,
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get role information for token
    from app.models.user import Role, User
    role = db.query(Role).filter(Role.id == user.role_id).first()
    role_name = role.name if role else "user"
    
    # Get organization_id from user
    user_record = db.query(User).filter(User.id == user.id).first()
    organization_id = user_record.organization_id if user_record else 1
    
    # Create token data and access token
    token_data = AuthService.create_token_data(
        user_id=user.id,
        email=user.email,
        role_id=user.role_id,
        role_name=role_name,
        organization_id=organization_id,
    )
    
    access_token = create_access_token(data=token_data.dict())
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserTokenResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            role_id=user.role_id,
            role_name=role_name,
        ),
    )


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="User Registration",
    description="Register a new user and receive JWT access token",
)
async def register(
    register_data: RegisterRequest,
    db: Session = Depends(get_db),
) -> RegisterResponse:
    """
    User registration endpoint.
    
    Create a new user account with email and password. Returns JWT token for auto-login.
    
    Args:
        register_data: Registration request with email, password, username, full_name
        db: Database session
        
    Returns:
        RegisterResponse with user info and access token
        
    Raises:
        HTTPException: 400 if email/username exists, 422 if validation fails
    """
    # Register the user
    new_user, error = AuthService.register_user(
        db=db,
        email=register_data.email,
        password=register_data.password,
        username=register_data.username,
        full_name=register_data.full_name,
        role_name=register_data.role_name,
        position_id=None,  # Position can be set later by admin
        current_user=None  # No admin check for public registration
    )
    
    if not new_user:
        # Determine appropriate error status code
        if "already" in error.lower() or "taken" in error.lower():
            status_code = status.HTTP_400_BAD_REQUEST
        else:
            status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
        
        raise HTTPException(
            status_code=status_code,
            detail=error,
        )
    
    # Get role information
    from app.models.user import Role
    role = db.query(Role).filter(Role.id == new_user.role_id).first()
    role_name = role.name if role else "user"
    
    # Get organization_id from created user
    organization_id = new_user.organization_id if new_user else 1
    
    # Create token data and access token (auto-login)
    token_data = AuthService.create_token_data(
        user_id=new_user.id,
        email=new_user.email,
        role_id=new_user.role_id,
        role_name=role_name,
        organization_id=organization_id,
    )
    
    access_token = create_access_token(data=token_data.dict())
    
    return RegisterResponse(
        id=new_user.id,
        email=new_user.email,
        username=new_user.username,
        full_name=new_user.full_name,
        role_id=new_user.role_id,
        role_name=role_name,
        access_token=access_token,
        token_type="bearer",
    )


@router.get(
    "/me",
    response_model=CurrentUserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Current User",
    description="Get current authenticated user information",
)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CurrentUserResponse:
    """
    Get current user endpoint.
    
    Requires valid JWT token in Authorization header.
    
    Args:
        current_user: Current authenticated user (injected by dependency)
        db: Database session
        
    Returns:
        CurrentUserResponse with full user information
        
    Raises:
        HTTPException: 401 if token is invalid, 404 if user not found
    """
    from app.models.user import User, Role
    
    # Get full user data from database
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Get role information
    role = db.query(Role).filter(Role.id == user.role_id).first()
    role_name = role.name if role else "unknown"
    
    return CurrentUserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        is_active=user.is_active,
        role_id=user.role_id,
        role_name=role_name,
        position_id=user.position_id,
        organization_id=user.organization_id,
    )
