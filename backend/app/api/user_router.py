"""User management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import get_current_user
from app.schemas.auth import UserResponse, UserUpdateRequest, UserListResponse, CurrentUserResponse
from app.services.user_service import UserService
from app.models.user import Role

router = APIRouter(prefix="/users", tags=["Users"])


# ============================================================================
# HELPER FUNCTIONS FOR AUTHORIZATION
# ============================================================================

def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Dependency to check if user is admin.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user dict if admin
        
    Raises:
        HTTPException: 403 if not admin
    """
    if current_user.get("role_name") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can perform this action"
        )
    return current_user


def check_user_access(user_id: int, current_user: dict) -> None:
    """
    Check if user can access another user's data.
    
    Authorization rules:
    - Users can only access their own data
    - Admins can access any user's data
    
    Args:
        user_id: Target user ID
        current_user: Current authenticated user
        
    Raises:
        HTTPException: 403 if not authorized
    """
    if current_user.get("user_id") != user_id and current_user.get("role_name") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this user's data"
        )


# ============================================================================
# GET /users - List all users (ADMIN ONLY)
# ============================================================================

@router.get(
    "",
    response_model=UserListResponse,
    summary="List all users",
    description="Retrieve all users with pagination. Admins only.",
    status_code=status.HTTP_200_OK
)
async def list_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserListResponse:
    """
    List all users with pagination (admin only).
    
    Authorization:
    - Only admins can list all users
    - Returns 403 Forbidden if user is not admin
    
    Args:
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        current_user: Current authenticated admin user (required)
        db: Database session
        
    Returns:
        UserListResponse with total count and list of users
        
    Raises:
        HTTPException: 401 if not authenticated, 403 if not admin
    """
    users = UserService.get_all_users(db, skip, limit)
    total = UserService.get_user_count(db)
    
    return UserListResponse(
        total=total,
        skip=skip,
        limit=limit,
        users=users
    )


# ============================================================================
# GET /users/{id} - Get single user
# ============================================================================

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve a user by ID. Users can access their own data, admins can access any user.",
    status_code=status.HTTP_200_OK
)
async def get_user(
    user_id: int = Path(..., gt=0, description="User ID"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Get a user by ID.
    
    Authorization:
    - Users can only access their own data
    - Admins can access any user
    - Returns 403 Forbidden if not authorized
    - Returns 404 Not Found if user doesn't exist
    
    Args:
        user_id: ID of user to retrieve
        current_user: Current authenticated user (required)
        db: Database session
        
    Returns:
        UserResponse with user details (no password)
        
    Raises:
        HTTPException: 401 if not authenticated
        HTTPException: 403 if not authorized (access other's data as non-admin)
        HTTPException: 404 if user not found
    """
    # Check authorization
    check_user_access(user_id, current_user)
    
    # Get user
    user = UserService.get_user_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(**user)


# ============================================================================
# PUT /users/{id} - Update user
# ============================================================================

@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update a user's information. Users can update their own profile, admins can update any user.",
    status_code=status.HTTP_200_OK
)
async def update_user(
    user_id: int = Path(..., gt=0, description="User ID to update"),
    update_data: UserUpdateRequest = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Update a user's information.
    
    Authorization:
    - Users can only update their own profile
    - Admins can update any user
    - Returns 403 Forbidden if not authorized
    - Returns 404 Not Found if user doesn't exist
    
    Note: Password updates are not allowed via this endpoint (separate endpoint required)
    
    Args:
        user_id: ID of user to update
        update_data: UserUpdateRequest with fields to update
        current_user: Current authenticated user (required)
        db: Database session
        
    Returns:
        UserResponse with updated user details
        
    Raises:
        HTTPException: 401 if not authenticated
        HTTPException: 400 if email/username already in use
        HTTPException: 403 if not authorized
        HTTPException: 404 if user not found
    """
    # Check authorization
    check_user_access(user_id, current_user)
    
    # Update user
    updated_user, error = UserService.update_user(
        db=db,
        user_id=user_id,
        email=update_data.email,
        username=update_data.username,
        full_name=update_data.full_name,
        position_id=update_data.position_id
    )
    
    if error:
        if "already in use" in error or "already taken" in error:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error
            )
    
    return UserResponse(**updated_user)


# ============================================================================
# DELETE /users/{id} - Delete user (ADMIN ONLY)
# ============================================================================

@router.delete(
    "/{user_id}",
    summary="Delete user",
    description="Delete a user by ID. Admins only.",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_user(
    user_id: int = Path(..., gt=0, description="User ID to delete"),
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """
    Delete a user (admin only).
    
    Authorization:
    - Only admins can delete users
    - Returns 403 Forbidden if user is not admin
    - Returns 404 Not Found if user doesn't exist
    
    Args:
        user_id: ID of user to delete
        current_user: Current authenticated admin user (required)
        db: Database session
        
    Raises:
        HTTPException: 401 if not authenticated
        HTTPException: 403 if not admin
        HTTPException: 404 if user not found
    """
    # Delete user
    success, error = UserService.delete_user(db, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )


# ============================================================================
# GET /users/me - Get current user (convenience endpoint)
# ============================================================================

@router.get(
    "/me",
    response_model=CurrentUserResponse,
    summary="Get current user",
    description="Get information about the currently authenticated user.",
    status_code=status.HTTP_200_OK
)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CurrentUserResponse:
    """
    Get current authenticated user's information.
    
    This is a convenience endpoint that returns the current user's data.
    Equivalent to GET /users/{id} where id is the current user.
    
    Args:
        current_user: Current authenticated user (required)
        db: Database session
        
    Returns:
        CurrentUserResponse with current user's details
        
    Raises:
        HTTPException: 401 if not authenticated
    """
    user = UserService.get_user_by_id(db, current_user.get("id"))
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return CurrentUserResponse(**user)
