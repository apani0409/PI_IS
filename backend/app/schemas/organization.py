"""Pydantic schemas for organization management."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class OrganizationCreateRequest(BaseModel):
    """Create organization request schema."""
    
    name: str = Field(..., min_length=2, max_length=200, description="Organization name (must be unique)")
    code: str = Field(..., min_length=2, max_length=50, description="Organization code (must be unique)")
    description: Optional[str] = Field(None, max_length=1000, description="Organization description")
    email: Optional[str] = Field(None, description="Organization email address")
    phone: Optional[str] = Field(None, max_length=20, description="Organization phone number")
    address: Optional[str] = Field(None, max_length=500, description="Organization address")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Acme Corporation",
                "code": "ACME-001",
                "description": "Leading service provider in the region",
                "email": "contact@acme.org",
                "phone": "+1-555-0100",
                "address": "123 Business St, City, State 12345"
            }
        }


class OrganizationUpdateRequest(BaseModel):
    """Update organization request schema."""
    
    name: Optional[str] = Field(None, min_length=2, max_length=200, description="Organization name")
    description: Optional[str] = Field(None, max_length=1000, description="Organization description")
    email: Optional[str] = Field(None, description="Organization email address")
    phone: Optional[str] = Field(None, max_length=20, description="Organization phone number")
    address: Optional[str] = Field(None, max_length=500, description="Organization address")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Acme Corporation Updated",
                "email": "newemail@acme.org",
                "phone": "+1-555-0101"
            }
        }


class OrganizationResponse(BaseModel):
    """Organization response schema."""
    
    id: int = Field(..., description="Organization ID")
    name: str = Field(..., description="Organization name")
    code: str = Field(..., description="Organization code")
    description: Optional[str] = Field(None, description="Organization description")
    email: Optional[str] = Field(None, description="Organization email")
    phone: Optional[str] = Field(None, description="Organization phone")
    address: Optional[str] = Field(None, description="Organization address")
    created_at: datetime = Field(..., description="Organization creation timestamp")
    updated_at: datetime = Field(..., description="Organization last update timestamp")
    user_count: int = Field(default=0, description="Number of users in organization")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Acme Corporation",
                "code": "ACME-001",
                "description": "Leading service provider in the region",
                "email": "contact@acme.org",
                "phone": "+1-555-0100",
                "address": "123 Business St, City, State 12345",
                "created_at": "2026-03-17T10:30:00",
                "updated_at": "2026-03-17T10:30:00",
                "user_count": 5
            }
        }
        from_attributes = True


class OrganizationDetailResponse(BaseModel):
    """Organization detail response (includes stats)."""
    
    id: int = Field(..., description="Organization ID")
    name: str = Field(..., description="Organization name")
    code: str = Field(..., description="Organization code")
    description: Optional[str] = Field(None, description="Organization description")
    email: Optional[str] = Field(None, description="Organization email")
    phone: Optional[str] = Field(None, description="Organization phone")
    address: Optional[str] = Field(None, description="Organization address")
    created_at: datetime = Field(..., description="Organization creation timestamp")
    updated_at: datetime = Field(..., description="Organization last update timestamp")
    user_count: int = Field(default=0, description="Number of users in organization")
    area_count: int = Field(default=0, description="Number of areas in organization")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Acme Corporation",
                "code": "ACME-001",
                "description": "Leading service provider",
                "email": "contact@acme.org",
                "phone": "+1-555-0100",
                "address": "123 Business St",
                "created_at": "2026-03-17T10:30:00",
                "updated_at": "2026-03-17T10:30:00",
                "user_count": 5,
                "area_count": 3
            }
        }
        from_attributes = True


class OrganizationListResponse(BaseModel):
    """Response for listing organizations."""
    
    total: int = Field(..., description="Total number of organizations")
    skip: int = Field(..., description="Number of records skipped")
    limit: int = Field(..., description="Maximum records returned")
    organizations: list = Field(..., description="List of organizations")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 2,
                "skip": 0,
                "limit": 100,
                "organizations": [
                    {
                        "id": 1,
                        "name": "Acme Corporation",
                        "code": "ACME-001",
                        "description": "Leading service provider",
                        "email": "contact@acme.org",
                        "phone": "+1-555-0100",
                        "address": "123 Business St",
                        "created_at": "2026-03-17T10:30:00",
                        "updated_at": "2026-03-17T10:30:00",
                        "user_count": 5
                    }
                ]
            }
        }
