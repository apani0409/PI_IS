# Multi-Tenancy Quick Reference

## One-Line Summary

**Every database query, service method, and API endpoint must include `organization_id` to prevent cross-tenant data access.**

---

## Critical Rule

```python
# ✅ CORRECT
def get_areas(db: Session, organization_id: int):
    return db.query(Area).filter(Area.organization_id == organization_id).all()

# ❌ WRONG (DATA LEAK!)
def get_areas(db: Session):
    return db.query(Area).all()
```

---

## Three-Layer Enforcement

### Layer 1: Repository (Database Queries)

```python
# Template: get_by_id
@staticmethod
def get_by_id(db: Session, entity_id: int, organization_id: int):
    return db.query(Model).filter(
        Model.id == entity_id,
        Model.organization_id == organization_id  # ← CRITICAL
    ).first()

# Template: get_all
@staticmethod
def get_all(db: Session, organization_id: int, skip: int = 0, limit: int = 100):
    return db.query(Model).filter(
        Model.organization_id == organization_id  # ← CRITICAL
    ).offset(skip).limit(limit).all()

# Template: create
@staticmethod
def create(db: Session, organization_id: int, **kwargs):
    entity = Model(organization_id=organization_id, **kwargs)
    db.add(entity)
    db.commit()
    return entity

# Template: delete
@staticmethod
def delete(db: Session, entity_id: int, organization_id: int):
    entity = db.query(Model).filter(
        Model.id == entity_id,
        Model.organization_id == organization_id  # ← CRITICAL
    ).first()
    if not entity:
        return False
    db.delete(entity)
    db.commit()
    return True
```

### Layer 2: Service (Business Logic)

```python
class MyService:
    @staticmethod
    def get_entity(db: Session, entity_id: int, organization_id: int):
        # Repository handles org filtering
        entity = MyRepository.get_by_id(db, entity_id, organization_id)
        if not entity:
            return None
        return {...}
    
    @staticmethod
    def create_entity(
        db: Session,
        organization_id: int,  # ← Required parameter
        **kwargs
    ) -> Tuple[Optional[dict], Optional[str]]:
        try:
            entity = MyRepository.create(db, organization_id, **kwargs)
            return entity_dict, None
        except MultiTenancyError as e:
            return None, str(e)
```

### Layer 3: API (HTTP Endpoints)

```python
@router.get("/entities/{entity_id}")
async def get_entity(
    entity_id: int,
    current_user: dict = Depends(get_current_user),  # Contains org_id
    db: Session = Depends(get_db)
):
    organization_id = current_user["organization_id"]  # From JWT
    
    entity = MyService.get_entity(db, entity_id, organization_id)
    if not entity:
        raise HTTPException(status_code=404)
    
    return entity
```

---

## Data Models

### All Tenant Tables Have organization_id

```python
class MyEntity(Base):
    id = Column(Integer, primary_key=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    # ... other fields ...
```

### Unique Constraints Include organization_id

```python
class MyEntity(Base):
    __table_args__ = (
        UniqueConstraint("organization_id", "name"),  # Org-scoped
    )
```

---

## Validation Patterns

### Validate Organization Membership

```python
from app.core.multi_tenancy import OrganizationIsolationHelper, MultiTenancyError

# Verify user in organization
OrganizationIsolationHelper.verify_organization_access(
    db, user_id, organization_id
)

# Validate entity belongs to org
OrganizationIsolationHelper.validate_entity_organization(
    db, entity, expected_organization_id
)

# Check relationships are in same org
OrganizationIsolationHelper.validate_cross_org_references(
    db, parent_org_id, child_entity
)
```

### Error Handling

```python
try:
    entity = Repository.create(db, organization_id, ...)
except MultiTenancyError as e:
    # Handle isolation violation
    return None, str(e)
```

---

## Common Operations

### Create Entity in Organization

```python
def create(db: Session, organization_id: int, name: str):
    # Validate parent (if any)
    parent = db.query(Parent).filter(
        Parent.organization_id == organization_id
    ).first()
    
    if not parent:
        raise MultiTenancyError(f"Parent not in org {organization_id}")
    
    # Create entity
    entity = Model(organization_id=organization_id, name=name)
    db.add(entity)
    db.commit()
    return entity
```

### Get Entities for User

```python
def get_for_user(db: Session, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return []
    
    # Get entities in user's org
    return db.query(Model).filter(
        Model.organization_id == user.organization_id
    ).all()
```

### Update Entity

```python
def update(db: Session, entity_id: int, organization_id: int, **kwargs):
    entity = db.query(Model).filter(
        Model.id == entity_id,
        Model.organization_id == organization_id  # Verify ownership
    ).first()
    
    if not entity:
        return None
    
    for key, value in kwargs.items():
        setattr(entity, key, value)
    
    db.commit()
    return entity
```

### Delete Entity

```python
def delete(db: Session, entity_id: int, organization_id: int):
    entity = db.query(Model).filter(
        Model.id == entity_id,
        Model.organization_id == organization_id  # Verify ownership
    ).first()
    
    if not entity:
        return False
    
    db.delete(entity)
    db.commit()
    return True
```

---

## JWT Token Contents

```python
# When user logs in, JWT contains:
{
    "user_id": 123,
    "email": "user@example.com",
    "role_id": 1,
    "role_name": "admin",
    "organization_id": 1  # ← Used for tenant isolation
}
```

## Extract Organization from Request

```python
from fastapi import Depends

def get_current_user(token: str = Depends(HTTPBearer())) -> dict:
    payload = verify_token(token)
    return payload

# In endpoint:
@router.post("/areas/")
async def create_area(
    request: AreaCreateRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    organization_id = current_user["organization_id"]  # From JWT
    # Pass to service...
```

---

## File Structure Reference

```
app/
├── core/
│   └── multi_tenancy.py ← Validation utilities
│
├── repositories/
│   ├── organization_structure_repository.py ← Area, Dept, Section, Unit
│   └── entity_repository.py ← Position, Function, Workload
│
├── services/
│   ├── organization_structure_service.py
│   └── workload_service.py
│
├── models/
│   ├── organization.py ← Add organization_id to new models
│   ├── position.py ← Has organization_id
│   ├── function.py ← Has organization_id
│   └── workload.py ← Has organization_id
│
└── api/
    └── routers/ ← Extract org_id from JWT
```

---

## New Entity Checklist

When adding a new organization-scoped entity:

- [ ] Add `organization_id = Column(...)` to model
- [ ] Make `nullable=False, index=True`
- [ ] Add `ForeignKey("organizations.id")`
- [ ] Update unique constraints to include `organization_id`
- [ ] Create Repository with org-filtering methods
- [ ] Create Service with organization_id parameter
- [ ] Update API endpoints to extract org_id from JWT
- [ ] Write tests for organization isolation

---

## Testing Multi-Tenancy

```python
def test_org_isolation():
    org1 = create_organization("Org 1")
    org2 = create_organization("Org 2")
    
    area1 = create_area(org_id=org1.id)
    area2 = create_area(org_id=org2.id)
    
    # Org 1 user can see area1
    areas = AreaRepository.get_all(db, org_id=org1.id)
    assert area1 in areas
    assert area2 not in areas
    
    # Org 2 user can see area2
    areas = AreaRepository.get_all(db, org_id=org2.id)
    assert area2 in areas
    assert area1 not in areas
```

---

## Troubleshooting

### Error: "Organization ID required"
**Cause:** Repository method called without organization_id  
**Fix:** Add organization_id parameter

### Error: "Entity not found"
**Cause:** Entity exists but in different organization  
**Fix:** Verify user accessing their org's data

### Error: "Foreign key constraint failed"
**Cause:** Trying to link entities from different orgs  
**Fix:** Validate parent-child belong to same org

### No database indexes on organization_id
**Cause:** Migration not run  
**Fix:** Run `python3 migrate_multi_tenancy.py`

---

## Key Takeaways

1. **Every query must filter by organization_id**
2. **Every service method must receive organization_id**
3. **Every API endpoint must extract org_id from JWT**
4. **Never trust user input for organization_id**
5. **Always return 404 for cross-org access attempts**
6. **Test organization isolation thoroughly**

---

**Status:** Production Ready  
**Last Updated:** March 2026
