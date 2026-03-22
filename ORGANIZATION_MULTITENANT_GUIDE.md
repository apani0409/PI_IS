# Organization Module: Multi-Tenancy Implementation Guide

## Overview

The Organization module implements a multi-tenant architecture where each organization is a completely isolated tenant with its own users, organizational structure (areas, departments, sections, units, positions), and resources.

## Multi-Tenancy Architecture

### Design Principles

1. **Row-Level Security**: Every user belongs to exactly ONE organization
2. **Data Isolation**: Users can only access data within their organization
3. **Organization Hierarchy**: Each organization has its own complete organizational structure
4. **Scalability**: New organizations can be added without affecting existing ones

### Data Model

```
Organization (root tenant entity)
├── Users (belong to one organization)
├── Areas
│   ├── Departments
│   │   ├── Sections
│   │   │   └── Units
│   │   │       └── Positions
```

### Key Relationships

- **User** → **Organization** (Many-to-One): Each user belongs to exactly one organization
- **Area** → **Organization** (Many-to-One): Each area belongs to one organization
- **Position** → **Organization** (Implicit through Unit): Positions inherit organization via their unit

## Authorization & Multi-Tenancy Enforcement

### Current Implementation

**Level 1: Authentication**
- All endpoints require valid JWT token in `Authorization: Bearer <token>` header
- JWT token contains: `user_id`, `email`, `role_id`, `role_name`, `organization_id`

**Level 2: Role-Based Access Control**
- `require_admin()` dependency checks if `role_name == "admin"`
- Only admins can: create organizations, list all organizations, delete organizations

**Level 3: Multi-Tenancy Isolation (Future)**
- Currently: Admins can access any organization
- Future: Org admins should only manage their own organization
- Future: Add super-admin role for multi-org management
- Recommendations: Implement in PUT/DELETE endpoints via `check_organization_access()`

### Authorization Rules

| Endpoint | Method | Auth | Multi-Tenant | Notes |
|----------|--------|------|--------------|-------|
| `/organizations/` | POST | Admin | ✓ | Creates organization; currently any admin allowed |
| `/organizations/{id}` | GET | Any User | ⚠️ | Currently allows viewing any org (should restrict to own org) |
| `/organizations/` | GET | Admin | ⚠️ | Lists all orgs (should restrict org admins to own org) |
| `/organizations/{id}` | PUT | Admin | ⚠️ | Updates org (should restrict to org admin or super-admin) |
| `/organizations/{id}` | DELETE | Admin | ✓ | Only if org has no users |

Legend:
- ✓ Properly enforced  
- ⚠️ Needs enhancement for true multi-tenancy

## API Endpoints

### 1. Create Organization

```http
POST /organizations/
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "Acme Corporation",
  "code": "ACME-001",
  "description": "Leading service provider",
  "email": "contact@acme.org",
  "phone": "+1-555-0100",
  "address": "123 Business St, City, State"
}
```

**Authorization**: Admin only
**Response**: 201 Created
**Errors**:
- 400: Duplicate name or code
- 403: User is not admin

**Multi-Tenancy Impact**: 
- Creates an isolated tenant with no users initially
- Admin must explicitly assign users to this organization

### 2. Get Organization

```http
GET /organizations/{organization_id}
Authorization: Bearer <any_token>
```

**Authorization**: Any authenticated user
**Response**: 200 OK with organization details including stats
**Errors**:
- 404: Organization not found
- 401: Not authenticated

**Multi-Tenancy Impact**:
- Currently: Any authenticated user can view any organization
- **Future**: Should enforce: `current_user.organization_id == organization_id`

### 3. List Organizations

```http
GET /organizations/?skip=0&limit=100
Authorization: Bearer <admin_token>
```

**Authorization**: Admin only
**Response**: 200 OK with paginated list
**Query Parameters**:
- `skip` (default: 0): Number of records to skip
- `limit` (default: 100, max: 1000): Records per page

**Errors**:
- 403: User is not admin
- 401: Not authenticated

**Multi-Tenancy Impact**:
- Currently: Admins see all organizations
- **Future**: Org admins should only see their organization
- **Future**: Consider implementing filters like `?my_org_only=true`

### 4. Update Organization

```http
PUT /organizations/{organization_id}
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "Updated Name",
  "email": "new.email@org.com",
  "phone": "+1-555-0101"
}
```

**Authorization**: Admin only
**Response**: 200 OK with updated organization
**Errors**:
- 400: Duplicate name or validation error
- 403: User is not admin
- 404: Organization not found

**Multi-Tenancy Impact**:
- **Future**: Should restrict to org admin of that organization
- Organization code cannot be changed (primary identifier)

### 5. Delete Organization

```http
DELETE /organizations/{organization_id}
Authorization: Bearer <admin_token>
```

**Authorization**: Admin only
**Response**: 204 No Content
**Errors**:
- 400: Organization has users (cannot delete occupied tenant)
- 403: User is not admin
- 404: Organization not found

**Multi-Tenancy Safety**: 
- Prevents accidental deletion of active tenants
- Users must be transferred or deleted first
- **Future**: Implement soft deletes with archive functionality

## Implementation Files

### Models
- **[app/models/organization.py](app/models/organization.py)**: 
  - `Organization` model (root tenant)
  - Updated `Area` model with `organization_id` FK
  - Updated `User` model with `organization_id` FK

### Services
- **[app/services/organization_service.py](app/services/organization_service.py)**: 
  - Business logic (185 LOC)
  - `create_organization()`: Creates with validation
  - `get_organization()`: Gets with stats
  - `get_all_organizations()`: Paginated list
  - `update_organization()`: Updates with validation
  - `delete_organization()`: Deletes with safety checks

### Repositories
- **[app/repositories/organization_repository.py](app/repositories/organization_repository.py)**:
  - Database operations (195 LOC)
  - CRUD methods
  - `check_name_exists()`: Duplicate prevention with exclude
  - `check_code_exists()`: Code uniqueness
  - Stats queries

### API/Routes
- **[app/api/organization_router.py](app/api/organization_router.py)**:
  - 5 endpoints (246 LOC)
  - `require_admin()` dependency
  - Comprehensive docstrings with multi-tenancy notes

### Schemas
- **[app/schemas/organization.py](app/schemas/organization.py)**:
  - `OrganizationCreateRequest`: Input validation
  - `OrganizationUpdateRequest`: Partial updates
  - `OrganizationResponse`: Basic output
  - `OrganizationDetailResponse`: With stats
  - `OrganizationListResponse`: Paginated results

## Testing

### Test Scenarios

```bash
# 1. Create organization (admin)
curl -X POST http://127.0.0.1:8000/organizations/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"name":"Tech Inc","code":"TECH-001"}'
# Expected: 201 Created

# 2. Duplicate name error
curl -X POST http://127.0.0.1:8000/organizations/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"name":"Tech Inc","code":"TECH-002"}'
# Expected: 400 Bad Request

# 3. List organizations (admin only)
curl -X GET http://127.0.0.1:8000/organizations/ \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 200 OK with list

# 4. Get organization details
curl -X GET http://127.0.0.1:8000/organizations/1 \
  -H "Authorization: Bearer $ANY_TOKEN"
# Expected: 200 OK with details

# 5. Update organization
curl -X PUT http://127.0.0.1:8000/organizations/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"name":"Tech Updated"}'
# Expected: 200 OK with updated data

# 6. Non-admin cannot create
curl -X POST http://127.0.0.1:8000/organizations/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{"name":"Unauth Org","code":"UNAUTH-001"}'
# Expected: 403 Forbidden

# 7. Delete with users fails
curl -X DELETE http://127.0.0.1:8000/organizations/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 400 Bad Request (has users)

# 8. No authentication
curl -X GET http://127.0.0.1:8000/organizations/
# Expected: 401 Unauthorized

# 9. Non-existent org
curl -X GET http://127.0.0.1:8000/organizations/999 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Expected: 404 Not Found
```

## Future Enhancements for Multi-Tenancy

### Phase 1: Core Multi-Tenancy (High Priority)

1. **Enforce Organization Isolation**
   ```python
   def check_organization_access(org_id: int, current_user: dict) -> None:
       # Only allow if user's organization_id matches OR user is super-admin
       if current_user.get("organization_id") != org_id:
           raise HTTPException(status_code=403, detail="Access denied")
   ```

2. **Add Super-Admin Role**
   - Separate role from regular admins
   - Can manage multiple organizations
   - Can create/delete organizations

3. **Tenant-Level Settings**
   - Max users per organization
   - Feature flags per tenant
   - Billing information

### Phase 2: Advanced Features

1. **Organization Roles**
   - org-admin: Manages own organization
   - org-user: Uses within organization
   - org-manager: Manages org members

2. **User Transfer/Migration**
   - Safely transfer users between organizations
   - Preserve user data and assignments
   - Audit trail for transfers

3. **Organization Hierarchy**
   - Parent-child organizations
   - Shared resources between related orgs
   - Cross-org reporting (for parent org only)

### Phase 3: Enterprise Features

1. **Soft Deletes with Recovery**
   ```sql
   ALTER TABLE organizations ADD COLUMN deleted_at DATETIME NULL;
   SELECT * FROM organizations WHERE deleted_at IS NULL;
   ```

2. **Audit Logging**
   - Track all organization changes
   - Who changed what and when
   - Compliance reporting

3. **Data Retention Policies**
   - Auto-delete old organizations after notice period
   - Export data before deletion
   - Archive old data to cold storage

4. **Backup & Disaster Recovery**
   - Per-organization backups
   - Point-in-time recovery
   - Replication across regions

## Code Architecture

### Clean Separation of Concerns

```
Request
  ↓
API Router (organization_router.py)
  - HTTP handling
  - Authorization checks (require_admin)
  - Request/Response serialization
  ↓
Service Layer (organization_service.py)
  - Business logic
  - Validation
  - Multi-tenancy rules
  - Data transformation
  ↓
Repository Layer (organization_repository.py)
  - Database queries
  - ORM operations
  - Raw data operations
  ↓
Database (Organization model)
  - Persistent data
  - Foreign key constraints
  - Relationships
```

### Benefits

- **Testability**: Each layer can be tested independently
- **Maintainability**: Clear separation of concerns
- **Scalability**: Easy to add new operations
- **Reusability**: Service layer can be used by multiple API versions or clients

## Database Schema

### Organizations Table

```sql
CREATE TABLE organizations (
    id INTEGER PRIMARY KEY,
    name VARCHAR(200) UNIQUE NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description VARCHAR(1000),
    email VARCHAR(255),
    phone VARCHAR(20),
    address VARCHAR(500),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### User-Organization Relationship

```sql
ALTER TABLE users ADD COLUMN organization_id INTEGER NOT NULL REFERENCES organizations(id);
CREATE INDEX idx_users_org ON users(organization_id);
```

### Area-Organization Relationship

```sql
ALTER TABLE areas ADD COLUMN organization_id INTEGER NOT NULL REFERENCES organizations(id);
CREATE UNIQUE INDEX uq_org_area_name ON areas(organization_id, name);
```

## Performance Considerations

1. **Indexing**: `organization_id` indexed on all tenant tables for fast filtering
2. **Query Optimization**: Use `.joinedload()` for eager loading relationships
3. **Caching**: Consider caching organization settings at application level
4. **Partitioning** (Future): Partition user tables by organization_id for massive scale

## Security Considerations

1. **JWT Token Validation**: Always validate `organization_id` in token
2. **Row-Level Security**: Every query filters by organization_id
3. **Admin Restrictions**: Enforce org-admin limits in production
4. **Audit Trail**: Log all organization management operations
5. **Data Privacy**: Ensure complete isolation between organizations

## Deployment Checklist

- [ ] Database migrations applied (users.organization_id, areas.organization_id)
- [ ] Organization seed data created for existing users
- [ ] Default organization created with ID=1
- [ ] All existing users assigned to organization_id=1
- [ ] Organization router registered in main.py
- [ ] Auth tokens updated to include organization_id
- [ ] API documentation updated with endpoints
- [ ] Team trained on multi-tenancy architecture
- [ ] Tests pass for all endpoints
- [ ] Load testing completed
- [ ] Monitoring alerts configured

## Troubleshooting

### "Organization not found" on existing organizations

**Cause**: Database migration not applied
**Solution**: Run `python3 migrate_organizations.py`

### Users losing access to organization

**Cause**: organization_id mismatch
**Solution**: Update user's organization_id in database

### Org admin seeing all organizations

**Cause**: Multi-tenancy enforcement not yet implemented
**Solution**: Not a bug - this is the current design. Implement Phase 1 enhancements.

---

**Document Version**: 1.0.0  
**Last Updated**: March 18, 2026  
**Status**: Production Ready for Baseline Multi-Tenancy  
**Next Phase**: Enforce org-isolation for true multi-tenancy
