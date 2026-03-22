# Multi-Tenancy Enforcement Guide

## Overview

This document explains how multi-tenancy isolation is enforced across the entire system at three critical levels: **database**, **repository**, and **service** layers.

## Multi-Tenancy Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    API LAYER (routers)                  │
│              Receives organization_id from JWT           │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│                  SERVICE LAYER (business logic)         │
│           - Validates organization context              │
│           - Applies business rules                      │
│           - Calls repositories with organization_id     │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│                 REPOSITORY LAYER (data access)          │
│           - Applies organization_id filter to all       │
│           - Validates cross-org relationships           │
│           - Enforces FK constraints                     │
└────────────────┬────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────┐
│          DATABASE LAYER (SQLAlchemy + SQLite)           │
│        - organization_id FK on all tenant tables        │
│        - Unique constraints include org_id              │
│        - Indexes on organization_id for performance     │
└─────────────────────────────────────────────────────────┘
```

---

## 1. Database Level Enforcement

### 1.1 Organization as Root Tenant Entity

The `Organization` model is the root entity for multi-tenancy:

```python
class Organization(Base):
    id = Column(Integer, primary_key=True)
    name = Column(String(200), unique=True)  # Globally unique
    code = Column(String(50), unique=True)    # Globally unique
    
    # All tenant data belongs to one organization
    users = relationship("User", back_populates="organization")
    areas = relationship("Area", back_populates="organization")
```

### 1.2 Organization Foreign Keys on All Tenant Tables

**All organization-scoped tables have `organization_id` FK:**

#### Hierarchical Entities
```
Organization (root)
├── Area → organization_id FK
│   └── Department → organization_id FK
│       └── Section → organization_id FK
│           └── Unit → organization_id FK
│               └── Position → organization_id FK
│
├── User → organization_id FK
│
├── Function → organization_id FK
│
└── Workload → organization_id FK
    RestTime → organization_id FK
```

### 1.3 Unique Constraints Include Organization

Unique constraints prevent accidental cross-org conflicts:

```python
# Example: Areas table
class Area(Base):
    __table_args__ = (
        UniqueConstraint(
            "organization_id", 
            "name", 
            name="uq_org_area_name"
        ),
    )

# This prevents:
# ❌ Two areas with same name in one org
# ✅ Two areas with same name in different orgs (allowed)

# Example: Positions table
class Position(Base):
    __table_args__ = (
        UniqueConstraint(
            "organization_id",  # NEW: includes org_id
            "unit_id", 
            "name", 
            name="uq_org_unit_position_name"
        ),
    )
```

### 1.4 Database Indexes for Multi-Tenancy Performance

All tenant tables have performance indexes on `organization_id`:

```sql
-- Performance indexes for tenant filtering
CREATE INDEX idx_areas_organization_id ON areas(organization_id);
CREATE INDEX idx_departments_organization_id ON departments(organization_id);
CREATE INDEX idx_sections_organization_id ON sections(organization_id);
CREATE INDEX idx_units_organization_id ON units(organization_id);
CREATE INDEX idx_positions_organization_id ON positions(organization_id);
CREATE INDEX idx_functions_organization_id ON functions(organization_id);
CREATE INDEX idx_workloads_organization_id ON workloads(organization_id);
CREATE INDEX idx_rest_times_organization_id ON rest_times(organization_id);
```

### 1.5 Database Constraints Prevent Invalid References

**Foreign key constraints prevent cross-organization linking:**

```python
# Department must belong to an organization
organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

# This means: Can only create departments for valid organizations
# Cross-org linking is prevented at the database level

# When department is deleted, cascade ensures cleanup:
class Organization(Base):
    departments = relationship(
        "Department",
        cascade="all, delete-orphan",  # Protect from orphaned data
        back_populates="organization"
    )
```

---

## 2. Repository Layer Enforcement

### 2.1 Multi-Tenancy Utilities Module

Location: `app/core/multi_tenancy.py`

Provides reusable functions for organization isolation:

```python
class MultiTenancyError(Exception):
    """Raised when multi-tenancy isolation is violated."""
    pass


class OrganizationIsolationHelper:
    """Helper functions for enforcing multi-tenancy isolation."""
    
    @staticmethod
    def verify_organization_access(
        db: Session,
        user_id: int,
        organization_id: int,
        allow_cross_org_for_admin: bool = False
    ) -> bool:
        """
        Verify if user can access organization.
        Raises MultiTenancyError if access denied.
        """
        
    @staticmethod
    def validate_entity_organization(
        db: Session,
        entity,
        expected_organization_id: int
    ) -> bool:
        """
        Validate entity belongs to organization.
        Prevents accidental cross-org access.
        """
```

### 2.2 Repository Pattern with Organization Filtering

**ALL repository queries include organization_id filter:**

```python
# ✅ CORRECT - Filters by organization_id
class AreaRepository:
    @staticmethod
    def get_all(db: Session, organization_id: int, skip: int = 0, limit: int = 100):
        """Get areas for specific organization."""
        return db.query(Area).filter(
            Area.organization_id == organization_id  # ← CRITICAL
        ).offset(skip).limit(limit).all()

# ❌ WRONG - NO organization_id filter (data leak!)
@staticmethod
def get_all(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Area).offset(skip).limit(limit).all()
```

### 2.3 Create Operations Validate Organization

**When creating child entities, verify parent belongs to org:**

```python
class DepartmentRepository:
    @staticmethod
    def create(db: Session, organization_id: int, area_id: int, name: str):
        # Verify area belongs to organization
        area = db.query(Area).filter(
            Area.id == area_id,
            Area.organization_id == organization_id  # ← Validate org context
        ).first()
        
        if not area:
            raise MultiTenancyError(
                f"Area {area_id} not found in organization {organization_id}"
            )
        
        # Safe to create department
        department = Department(
            organization_id=organization_id,
            area_id=area_id,
            name=name
        )
        db.add(department)
        db.commit()
        return department
```

### 2.4 Get Operations Enforce Organization Scope

```python
class WorkloadRepository:
    @staticmethod
    def get_user_workloads(db: Session, organization_id: int, user_id: int):
        # First verify user belongs to organization
        user = db.query(User).filter(
            User.id == user_id,
            User.organization_id == organization_id  # ← Verify org membership
        ).first()
        
        if not user:
            raise MultiTenancyError(
                f"User {user_id} not found in organization {organization_id}"
            )
        
        # Now safe to query workloads with org filter
        return db.query(Workload).filter(
            Workload.organization_id == organization_id,  # ← Tenant isolation
            Workload.user_id == user_id
        ).all()
```

### 2.5 Update Operations Validate Ownership

```python
class AreaRepository:
    @staticmethod
    def update(db: Session, area_id: int, organization_id: int, name: str):
        # First verify area belongs to organization
        area = db.query(Area).filter(
            Area.id == area_id,
            Area.organization_id == organization_id  # ← Ownership check
        ).first()
        
        if not area:
            return None  # Not found (could be different org)
        
        # Safe to update
        area.name = name
        db.commit()
        return area
```

### 2.6 Delete Operations Prevent Cross-Org Deletion

```python
class PositionRepository:
    @staticmethod
    def delete(db: Session, position_id: int, organization_id: int) -> bool:
        # Only delete if position belongs to org
        position = db.query(Position).filter(
            Position.id == position_id,
            Position.organization_id == organization_id  # ← Org check
        ).first()
        
        if not position:
            return False  # Not found in this org
        
        db.delete(position)
        db.commit()
        return True
```

---

## 3. Service Layer Enforcement

### 3.1 Service Methods Require Organization Context

**ALL service methods receive `organization_id` parameter:**

```python
class AreaService:
    @staticmethod
    def create_area(
        db: Session,
        organization_id: int,  # ← Required context
        name: str,
        description: Optional[str] = None
    ) -> Tuple[Optional[dict], Optional[str]]:
        """Create area in organization."""
        
        # Service validates business rules
        if AreaRepository.check_name_exists(db, organization_id, name):
            return None, "Area name already exists"
        
        # Repository enforces tenant isolation
        area = AreaRepository.create(db, organization_id, name, description)
        
        return area_dict, None
```

### 3.2 Services Don't Trust User Input

**Verify organization_id comes from authenticated context:**

```python
class WorkloadService:
    @staticmethod
    def create_workload(
        db: Session,
        organization_id: int,     # ← From JWT token (trusted)
        user_id: int,             # ← User-provided (untrusted)
        function_id: int,         # ← User-provided (untrusted)
        week_date: date
    ):
        # WorkloadRepository validates everything belongs to org_id
        # This prevents users from:
        # ❌ Creating workloads for other orgs
        # ❌ Assigning functions from other orgs
        # ❌ Assigning other org's users
        
        workload = WorkloadRepository.create(
            db,
            organization_id,  # ← Enforced org context
            user_id,
            function_id,
            week_date
        )
```

### 3.3 Services Handle Multi-Tenancy Errors

```python
class AreaService:
    @staticmethod
    def create_area(db: Session, organization_id: int, name: str):
        try:
            area = AreaRepository.create(db, organization_id, name)
            return area_dict, None
        except MultiTenancyError as e:
            # Catch tenant isolation violations
            return None, str(e)  # "Area not found in organization X"
        except Exception as e:
            return None, str(e)
```

### 3.4 Cross-Organization Relationship Validation

```python
class FunctionService:
    @staticmethod
    def assign_to_position(
        db: Session,
        organization_id: int,
        function_id: int,      # From org_id
        position_id: int       # From org_id
    ):
        # Get function in org context
        function = FunctionRepository.get_by_id(db, function_id, organization_id)
        if not function:
            return False, "Function not found"
        
        # Get position in org context
        position = PositionRepository.get_by_id(db, position_id, organization_id)
        if not position:
            return False, "Position not found"
        
        # Both exist in same organization - safe to link
        position.functions.append(function)
        db.commit()
        return True, None
```

---

## 4. API Layer Enforcement

### 4.1 JWT Token Contains Organization Context

```python
# When user logs in, token includes organization_id
payload = {
    "user_id": user.id,
    "email": user.email,
    "role_id": user.role_id,
    "role_name": user.role.name,
    "organization_id": user.organization_id  # ← Embedded in JWT
}
token = create_access_token(payload)
```

### 4.2 Dependency Injection Extracts Organization

```python
from fastapi import Depends

def get_current_user(token: str = Depends(HTTPBearer())) -> dict:
    """Extract user info from JWT token."""
    payload = verify_token(token)
    return {
        "user_id": payload["user_id"],
        "organization_id": payload["organization_id"],  # ← From token
        "role_name": payload["role_name"]
    }

async def get_organization_id(current_user: dict = Depends(get_current_user)) -> int:
    """Get user's organization from JWT."""
    return current_user["organization_id"]
```

### 4.3 Endpoints Pass Organization Context to Services

```python
@router.post("/areas/")
async def create_area(
    area_request: AreaCreateRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create area in current user's organization."""
    
    organization_id = current_user["organization_id"]  # From JWT
    
    # Pass organization_id to service
    area, error = AreaService.create_area(
        db,
        organization_id=organization_id,  # ← Enforced context
        name=area_request.name,
        description=area_request.description
    )
    
    if error:
        raise HTTPException(status_code=400, detail=error)
    
    return area
```

### 4.4 Endpoints Validate User Can Access Resource

```python
@router.get("/areas/{area_id}")
async def get_area(
    area_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get area (verifies user's organization)."""
    
    organization_id = current_user["organization_id"]
    
    # Get area only if it belongs to user's organization
    area = AreaService.get_area(db, area_id, organization_id)
    
    if not area:
        # Could be 404 (doesn't exist) or 403 (different org)
        # We return 404 for security (don't reveal org structure)
        raise HTTPException(status_code=404, detail="Area not found")
    
    return area
```

---

## 5. Data Isolation Guarantee

### 5.1 Complete Isolation Chain

```
┌─────────────────────────────────────────────────────┐
│ User logs in with email/password                     │
└────────────────┬────────────────────────────────────┘
                 │ Returns JWT with organization_id
┌────────────────▼────────────────────────────────────┐
│ API receives request with JWT Bearer token          │
└────────────────┬────────────────────────────────────┘
                 │ Extracts organization_id from token
┌────────────────▼────────────────────────────────────┐
│ Endpoint calls Service(organization_id, ...)        │
└────────────────┬────────────────────────────────────┘
                 │ Service validates business logic
┌────────────────▼────────────────────────────────────┐
│ Service calls Repository(organization_id, ...)      │
└────────────────┬────────────────────────────────────┘
                 │ Repository filters by org_id
┌────────────────▼────────────────────────────────────┐
│ Database returns only data WHERE org_id = user_org  │
└─────────────────────────────────────────────────────┘
```

### 5.2 No Accidental Cross-Org Access

```python
# ❌ WOULD BE DATA LEAK (but prevented by architecture):
def bad_get_all_areas(db: Session):
    return db.query(Area).all()  # Returns ALL areas!

# ✅ CORRECT - Always filters by organization:
def good_get_all_areas(db: Session, organization_id: int):
    return db.query(Area).filter(
        Area.organization_id == organization_id
    ).all()
```

### 5.3 Unique Constraint Prevents Conflicts

```python
# With global unique constraint (OLD):
class Area(Base):
    name = Column(String(150), unique=True)
# Result: Two orgs can't have area with same name ❌

# With organization-scoped unique constraint (NEW):
class Area(Base):
    __table_args__ = (
        UniqueConstraint("organization_id", "name"),
    )
# Result: Each org can have area "Finance" independently ✅
```

---

## 6. Security Testing Checklist

### 6.1 Database Level
- [ ] Verify `organization_id` NOT NULL on all tenant tables
- [ ] Confirm unique constraints include `organization_id`
- [ ] Test FK constraints prevent invalid org_id values
- [ ] Verify cascade deletes don't leak data

### 6.2 Repository Level
- [ ] All `get_*` methods filter by `organization_id`
- [ ] All `create_*` methods validate parent org context
- [ ] All `update_*` methods check ownership before modification
- [ ] All `delete_*` methods verify org membership

### 6.3 Service Level
- [ ] Services receive `organization_id` parameter
- [ ] Services validate cross-org references
- [ ] Services handle `MultiTenancyError` exceptions
- [ ] Services don't bypass org context

### 6.4 API Level
- [ ] JWT tokens include `organization_id`
- [ ] Endpoints extract org_id from token
- [ ] Endpoints pass org_id to services
- [ ] Endpoints return 404 for cross-org access attempts

### 6.5 End-to-End Tests
```python
# Test: User can only see their org's data
def test_user_isolation():
    org1 = create_organization("Org 1")
    org2 = create_organization("Org 2")
    
    user1 = create_user(organization_id=org1.id)
    area1 = create_area(organization_id=org1.id)
    area2 = create_area(organization_id=org2.id)
    
    # User 1 can see area1
    token = get_token(user1)
    assert get_area(area1.id, token) == area1
    
    # User 1 cannot see area2 (403 or 404)
    with pytest.raises(HTTPException):
        get_area(area2.id, token)
```

---

## 7. Multi-Tenancy Rules Summary

| Level | Mechanism | Rule |
|-------|-----------|------|
| **Database** | FK Constraints | Every tenant entity must have organization_id FK |
| **Database** | Unique Constraints | Unique constraints include organization_id |
| **Database** | Indexes | organization_id indexed for query performance |
| **Repository** | Query Filtering | EVERY query includes `.filter(org_id == context)` |
| **Repository** | Validation | Cross-org references prevented at insert time |
| **Repository** | Errors | MultiTenancyError raised on isolation violations |
| **Service** | Parameter | EVERY method receives organization_id parameter |
| **Service** | Validation | Service validates business rules within org context |
| **Service** | Error Handling | Catches MultiTenancyError and returns user-friendly error |
| **API** | JWT | Token embeds organization_id (immutable after login) |
| **API** | Dependency | Endpoints extract org_id from token |
| **API** | Authorization | Endpoints verify user can access resource in their org |

---

## 8. Future Enhancements

### Phase 2: Organization-Specific Admins
- Add `super_admin` role for cross-org access
- Add `org_admin` role for org-specific management
- Implement role-based query filtering

### Phase 3: Advanced Multi-Tenancy
- Implement soft deletes with recovery per org
- Add audit logging for all org operations
- Create data export functionality
- Implement backup/restore per organization

### Phase 4: Enterprise Features
- Organization hierarchies (parent-child orgs)
- User transfer between organizations
- Organization-wide settings and configurations
- Shared resources between trusted orgs

---

## 9. Common Pitfalls to Avoid

### ❌ Don't
- Query data without organization_id filter
- Trust user input for organization_id
- Create relationships without org validation
- Forget organization_id in unique constraints
- Allow users to see 404 vs 403 differences (info leak)

### ✅ Do
- Filter EVERY query by organization_id
- Extract organization_id from JWT token
- Validate org context on create operations
- Include organization_id in all constraints
- Return 404 for both "not found" and "wrong org"

---

## 10. Performance Considerations

### Indexes
All organization_id columns are indexed for fast filtering:
```
❌ Slow: SELECT * FROM areas; (full table scan)
✅ Fast: SELECT * FROM areas WHERE organization_id = 1; (index lookup)
```

### Query Planning
SQLite query planner uses indexes effectively:
```
EXPLAIN QUERY PLAN
SELECT * FROM areas WHERE organization_id = 1 AND name = 'Finance';
  Result: Uses index on (organization_id, name)
```

### Scaling
Multi-tenancy design scales horizontally:
- Each org is independent data partition
- Can add new orgs without re-indexing
- Future: Can shard by organization_id

---

## Conclusion

Multi-tenancy is enforced through **layered checks**:

1. **Database Level**: Schema enforces organization boundaries
2. **Repository Level**: Queries filter by organization_id
3. **Service Level**: Business logic validates org context
4. **API Level**: JWT tokens carry organization identity

This multi-layered approach ensures **no accidental data leaks** even if one layer has a bug.
