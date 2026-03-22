"""Pydantic schemas for authentication."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class LoginRequest(BaseModel):
    """Login request schema."""
    
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., min_length=6, description="User password")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "securepassword123"
            }
        }


class RegisterRequest(BaseModel):
    """User registration request schema."""
    
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(
        ...,
        min_length=8,
        description="Password (min 8 characters, must contain letters and numbers)"
    )
    username: str = Field(..., min_length=3, max_length=100, description="Username")
    full_name: str = Field(..., min_length=2, max_length=255, description="Full name")
    role_name: str = Field(default="user", description="Role (default: user, admin requires admin creation)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "newuser@example.com",
                "password": "SecurePass123",
                "username": "john.doe",
                "full_name": "John Doe",
                "role_name": "user"
            }
        }


class RegisterResponse(BaseModel):
    """User registration response schema."""
    
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    username: str = Field(..., description="Username")
    full_name: str = Field(..., description="Full name")
    role_id: int = Field(..., description="Role ID")
    role_name: str = Field(..., description="Role name")
    access_token: str = Field(..., description="JWT access token (auto-login after registration)")
    token_type: str = Field(default="bearer", description="Token type")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 2,
                "email": "newuser@example.com",
                "username": "john.doe",
                "full_name": "John Doe",
                "role_id": 2,
                "role_name": "user",
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }
        from_attributes = True


class TokenResponse(BaseModel):
    """Token response schema."""
    
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    user: "UserTokenResponse" = Field(..., description="Current user info")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user": {
                    "id": 1,
                    "email": "user@example.com",
                    "username": "john.doe",
                    "full_name": "John Doe",
                    "role_id": 2,
                    "role_name": "user"
                }
            }
        }


class UserTokenResponse(BaseModel):
    """User information in token response."""
    
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    username: str = Field(..., description="Username")
    full_name: str = Field(..., description="Full name")
    role_id: int = Field(..., description="Role ID")
    role_name: str = Field(..., description="Role name")
    
    class Config:
        from_attributes = True


class TokenData(BaseModel):
    """Token payload data."""
    
    user_id: int = Field(..., description="User ID in token")
    email: str = Field(..., description="User email in token")
    role_id: int = Field(..., description="Role ID in token")
    role_name: str = Field(..., description="Role name in token")


class UserLoginResponse(BaseModel):
    """User info returned on login."""
    
    id: int
    email: str
    username: str
    full_name: str
    is_active: bool
    role_id: int
    
    class Config:
        from_attributes = True


class CurrentUserResponse(BaseModel):
    """Current authenticated user information."""
    
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="Email address")
    username: str = Field(..., description="Username")
    full_name: str = Field(..., description="Full name")
    is_active: bool = Field(..., description="Account active status")
    role_id: int = Field(..., description="Role ID")
    role_name: str = Field(..., description="Role name")
    position_id: Optional[int] = Field(None, description="Position ID")
    organization_id: int = Field(..., description="Organization ID")
    
    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    """User response schema (no password exposure)."""
    
    id: int = Field(..., description="User ID")
    email: str = Field(..., description="Email address")
    username: str = Field(..., description="Username")
    full_name: str = Field(..., description="Full name")
    is_active: bool = Field(..., description="Account active status")
    role_id: int = Field(..., description="Role ID")
    role_name: str = Field(..., description="Role name")
    position_id: Optional[int] = Field(None, description="Position ID")
    organization_id: int = Field(..., description="Organization ID")
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "john@example.com",
                "username": "john.doe",
                "full_name": "John Doe",
                "is_active": True,
                "role_id": 2,
                "role_name": "user",
                "position_id": None,
                "organization_id": 1,
                "created_at": "2026-03-17T10:30:00",
                "updated_at": "2026-03-17T10:30:00"
            }
        }
        from_attributes = True


class UserUpdateRequest(BaseModel):
    """User update request schema."""
    
    email: Optional[EmailStr] = Field(None, description="New email address")
    username: Optional[str] = Field(None, min_length=3, max_length=100, description="New username")
    full_name: Optional[str] = Field(None, min_length=2, max_length=255, description="New full name")
    position_id: Optional[int] = Field(None, description="New position ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "newemail@example.com",
                "username": "john.newname",
                "full_name": "John Doe Updated",
                "position_id": 5
            }
        }


class UserListResponse(BaseModel):
    """Response for listing users (admin only)."""
    
    total: int = Field(..., description="Total number of users")
    skip: int = Field(..., description="Number of records skipped")
    limit: int = Field(..., description="Maximum records returned")
    users: list = Field(..., description="List of users")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 10,
                "skip": 0,
                "limit": 100,
                "users": [
                    {
                        "id": 1,
                        "email": "user1@example.com",
                        "username": "user1",
                        "full_name": "User One",
                        "is_active": True,
                        "role_id": 1,
                        "role_name": "admin",
                        "position_id": None,
                        "created_at": "2026-03-17T10:30:00",
                        "updated_at": "2026-03-17T10:30:00"
                    }
                ]
            }
        }
