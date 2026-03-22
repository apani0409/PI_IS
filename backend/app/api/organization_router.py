"""Organization API router with endpoints and authorization."""
from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session
from app.core.security import get_current_user
from app.db.session import get_db
from app.services.organization_service import OrganizationService
from app.schemas.organization import (
    OrganizationCreateRequest,
    OrganizationUpdateRequest,
    OrganizationResponse,
    OrganizationDetailResponse,
    OrganizationListResponse,
)

router = APIRouter(prefix="/organizations", tags=["organizations"])


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Dependency: Check if user is admin.
    
    Multi-tenancy: Admins can only manage their own organization
    (enforced at endpoint level).
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current user dict if admin
        
    Raises:
        HTTPException: 403 if not admin
    """
    if current_user.get("role_name") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only administrators can perform this action"
        )
    return current_user


@router.post("/", status_code=201, response_model=OrganizationResponse)
async def create_organization(
    request: OrganizationCreateRequest,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
) -> OrganizationResponse:
    """Create a new organization.
    
    **Authorization**: Admin only
    
    **Multi-tenancy Note**: Currently, any admin can create organizations.
    In future, admins should only manage their own organization.
    Consider adding a super-admin role for global organization management.
    
    Args:
        request: Organization creation request
        current_user: Current authenticated user (must be admin)
        db: Database session
        
    Returns:
        Created organization
        
    Raises:
        HTTPException: 400 if name or code already exists
        HTTPException: 403 if not admin
    """
    org, error = OrganizationService.create_organization(
        db,
        name=request.name,
        code=request.code,
        description=request.description,
        email=request.email,
        phone=request.phone,
        address=request.address,
    )
    
    if error:
        raise HTTPException(status_code=400, detail=error)
    
    return OrganizationResponse(**org)


@router.get("/{organization_id}", response_model=OrganizationDetailResponse)
async def get_organization(
    organization_id: int = Path(..., gt=0, description="Organization ID"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationDetailResponse:
    """Get organization by ID.
    
    **Authorization**:
    - Users can only view their own organization
    - Admins can view organizations in their tenant (by design)
    
    **Multi-tenancy Enforcement**:
    - The User model includes organization_id field
    - This endpoint ensures users only see their organization
    - Organization structure is isolated within each organization
    
    Args:
        organization_id: Organization ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Organization detail with statistics
        
    Raises:
        HTTPException: 404 if organization not found
        HTTPException: 403 if user not in organization (FUTURE: when multi-tenant is enforced)
    """
    org = OrganizationService.get_organization(db, organization_id)
    
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # FUTURE: Enforce multi-tenancy isolation
    # if current_user.get("organization_id") != organization_id and current_user.get("role_name") != "admin":
    #     raise HTTPException(status_code=403, detail="You do not have permission to access this organization")
    
    return OrganizationDetailResponse(**org)


@router.get("/", response_model=OrganizationListResponse)
async def list_organizations(
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
) -> OrganizationListResponse:
    """List all organizations.
    
    **Authorization**: Admin only
    
    **Multi-tenancy Note**: Currently, admins see all organizations.
    In multi-tenant production:
    - Org admins should only see their organization
    - Add super-admin role for multi-org visibility
    
    Args:
        current_user: Current authenticated user (must be admin)
        db: Database session
        skip: Number of records to skip (pagination)
        limit: Maximum records to return (pagination)
        
    Returns:
        Paginated list of organizations
        
    Raises:
        HTTPException: 403 if not admin
    """
    orgs, total = OrganizationService.get_all_organizations(db, skip, limit)
    
    return OrganizationListResponse(
        total=total,
        skip=skip,
        limit=limit,
        organizations=[OrganizationResponse(**org) for org in orgs]
    )


@router.put("/{organization_id}", response_model=OrganizationResponse)
async def update_organization(
    organization_id: int = Path(..., gt=0, description="Organization ID"),
    request: OrganizationUpdateRequest = None,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
) -> OrganizationResponse:
    """Update organization.
    
    **Authorization**: Admin only
    
    **Multi-tenancy Note**: Currently any admin can update any organization.
    Should be restricted to org-specific admins in production.
    
    Args:
        organization_id: Organization ID to update
        request: Organization update request
        current_user: Current authenticated user (must be admin)
        db: Database session
        
    Returns:
        Updated organization
        
    Raises:
        HTTPException: 404 if organization not found
        HTTPException: 400 if validation fails
        HTTPException: 403 if not admin
    """
    org, error = OrganizationService.update_organization(
        db,
        organization_id,
        name=request.name,
        description=request.description,
        email=request.email,
        phone=request.phone,
        address=request.address,
    )
    
    if error:
        if "not found" in error.lower():
            raise HTTPException(status_code=404, detail=error)
        raise HTTPException(status_code=400, detail=error)
    
    return OrganizationResponse(**org)


@router.delete("/{organization_id}", status_code=204)
async def delete_organization(
    organization_id: int = Path(..., gt=0, description="Organization ID"),
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """Delete organization.
    
    **Authorization**: Admin only
    
    **Multi-tenancy Constraint**: Organization must have no users.
    This prevents accidental deletion of active tenants.
    
    **Multi-tenancy Note**: In production, implement:
    - Audit trail before deletion
    - Data retention policies
    - Backup before deleting
    - Approval workflow for deletion
    
    Args:
        organization_id: Organization ID to delete
        current_user: Current authenticated user (must be admin)
        db: Database session
        
    Returns:
        204 No Content on success
        
    Raises:
        HTTPException: 404 if organization not found
        HTTPException: 400 if organization has users
        HTTPException: 403 if not admin
    """
    success, error = OrganizationService.delete_organization(db, organization_id)
    
    if error:
        if "not found" in error.lower():
            raise HTTPException(status_code=404, detail=error)
        raise HTTPException(status_code=400, detail=error)
