# User CRUD Operations Documentation

## Overview

Complete CRUD operations for the User entity with role-based authorization, validation, and clean architecture following FastAPI best practices.

## Architecture

### Layered Architecture

```
API Router Layer (user_router.py)
    ↓ (depends on)
Service Layer (user_service.py)
    ↓ (depends on)
Repository Layer (user_repository.py)
    ↓ (depends on)
Database (SQLAlchemy ORM)
```

### Separation of Concerns

- **Repository Layer**: Database operations only
- **Service Layer**: Business logic (validation, authorization checks, data transformation)
- **Router Layer**: HTTP handling and request/response mapping
- **Models**: Data entities
- **Schemas**: Pydantic validation models

---

## Authorization Rules

### Role-Based Access Control

| Operation | Non-Admin User | Admin User |
|-----------|---|---|
| **GET /users** (list all) | ❌ 403 Forbidden | ✅ Allowed |
| **GET /users/{id}** (own) | ✅ Allowed | ✅ Allowed |
| **GET /users/{id}** (other) | ❌ 403 Forbidden | ✅ Allowed |
| **PUT /users/{id}** (own) | ✅ Allowed | ✅ Allowed |
| **PUT /users/{id}** (other) | ❌ 403 Forbidden | ✅ Allowed |
| **DELETE /users/{id}** | ❌ 403 Forbidden | ✅ Allowed |

### Authorization Flow

```
1. Request arrives with JWT token (or without)
   ↓
2. get_current_user dependency validates JWT
   - Returns 401 if missing/invalid/expired
   - Extracts user_id, email, role_id, role_name
   ↓
3. Endpoint checks authorization
   - check_user_access() for GET/PUT
   - require_admin() for DELETE and GET /users
   ↓
4. If not authorized → 403 Forbidden
   If not authenticated → 401 Unauthorized
   ↓
5. Service layer processes request
6. Return 200/201/204 on success
```

---

## API Endpoints

### 1. GET /users - List All Users (Admin Only)

**Authorization**: Admin only

**Response**: 200 OK

```bash
curl -X GET http://127.0.0.1:8000/users \
  -H "Authorization: Bearer <admin_token>"
```

**Response Body**:
```json
{
  "total": 5,
  "skip": 0,
  "limit": 100,
  "users": [
    {
      "id": 1,
      "email": "user1@example.com",
      "username": "user1",
      "full_name": "User One",
      "is_active": true,
      "role_id": 1,
      "role_name": "user",
      "position_id": null,
      "created_at": "2026-03-17T10:30:00",
      "updated_at": "2026-03-17T10:30:00"
    }
  ]
}
```

**Query Parameters**:
- `skip` (int, default=0): Number of records to skip (pagination)
- `limit` (int, default=100, max=1000): Maximum records to return

**Error Responses**:
- `401 Unauthorized`: No token or invalid token
- `403 Forbidden`: User is not admin

---

### 2. GET /users/{id} - Get Single User

**Authorization**: User can access their own data, admins can access any user

**Response**: 200 OK

```bash
# User accessing their own data
curl -X GET http://127.0.0.1:8000/users/2 \
  -H "Authorization: Bearer <user_token>"
```

**Response Body**:
```json
{
  "id": 2,
  "email": "john@example.com",
  "username": "john.doe",
  "full_name": "John Doe",
  "is_active": true,
  "role_id": 1,
  "role_name": "user",
  "position_id": null,
  "created_at": "2026-03-17T10:30:00",
  "updated_at": "2026-03-17T10:30:00"
}
```

**Error Responses**:
- `401 Unauthorized`: No token or invalid token
- `403 Forbidden`: User is not admin and trying to access another user's data
- `404 Not Found`: User doesn't exist

---

### 3. PUT /users/{id} - Update User

**Authorization**: User can update their own profile, admins can update any user

**Response**: 200 OK

```bash
curl -X PUT http://127.0.0.1:8000/users/2 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <user_token>" \
  -d '{
    "email": "newemail@example.com",
    "username": "newusername",
    "full_name": "New Full Name",
    "position_id": 5
  }'
```

**Request Body** (all fields optional):
```json
{
  "email": "newemail@example.com",
  "username": "newusername",
  "full_name": "New Full Name",
  "position_id": 5
}
```

**Response Body**:
```json
{
  "id": 2,
  "email": "newemail@example.com",
  "username": "newusername",
  "full_name": "New Full Name",
  "is_active": true,
  "role_id": 1,
  "role_name": "user",
  "position_id": 5,
  "created_at": "2026-03-17T10:30:00",
  "updated_at": "2026-03-17T11:45:00"
}
```

**Validation Rules**:
- Email must be unique (excluding current user)
- Username must be unique (excluding current user)
- Username must be 3-100 characters
- Full name must be 2-255 characters
- Email must be valid format
- **Password updates NOT allowed** via this endpoint (separate endpoint required)

**Error Responses**:
- `400 Bad Request`: Email/username already in use
- `401 Unauthorized`: No token or invalid token
- `403 Forbidden`: User is not admin and trying to update another user's profile
- `404 Not Found`: User doesn't exist
- `422 Unprocessable Entity`: Invalid field values

---

### 4. DELETE /users/{id} - Delete User (Admin Only)

**Authorization**: Admin only

**Response**: 204 No Content

```bash
curl -X DELETE http://127.0.0.1:8000/users/1 \
  -H "Authorization: Bearer <admin_token>"
```

**Response**: Empty body, status 204 No Content

**Error Responses**:
- `401 Unauthorized`: No token or invalid token
- `403 Forbidden`: User is not admin
- `404 Not Found`: User doesn't exist

---

## Authorization Implementation Details

### 1. Dependency Injection Pattern

```python
@router.get("/users")
async def list_users(
    current_user: dict = Depends(require_admin),  # Checks admin role
    db: Session = Depends(get_db)
):
    # current_user is automatically injected and verified
```

### 2. Custom Authorization Functions

#### `require_admin(current_user: dict)`
- Checks if `current_user.get("role_name") == "admin"`
- Returns 403 Forbidden if not admin
- Used for endpoints that require admin access

#### `check_user_access(user_id: int, current_user: dict)`
- Checks if `current_user.get("user_id") == user_id` OR `current_user.get("role_name") == "admin"`
- Returns 403 Forbidden if neither condition is true
- Used for GET/PUT operations where users can access their own data

### 3. JWT Token Claims

Token contains:
```python
{
  "user_id": 2,
  "email": "john@example.com",
  "role_id": 1,
  "role_name": "user",
  "exp": 1773797600  # expiration timestamp
}
```

---

## Service Layer - Business Logic

### UserService Methods

#### `get_user_by_id(db: Session, user_id: int) -> Optional[dict]`
- Gets user from database
- Enriches with role information
- Returns user data as dictionary

#### `get_all_users(db: Session, skip: int = 0, limit: int = 100) -> List[dict]`
- Retrieves all users with pagination
- Enriches all users with role information
- Returns list of user data dictionaries

#### `update_user(db, user_id, email=None, username=None, full_name=None, position_id=None) -> Tuple[Optional[dict], Optional[str]]`
- Validates duplicate email (excluding current user)
- Validates duplicate username (excluding current user)
- Updates only provided fields
- Returns tuple: (updated_user_dict, error_message)
- Error message is None on success

#### `delete_user(db: Session, user_id: int) -> Tuple[bool, Optional[str]]`
- Deletes user from database
- Returns tuple: (success_boolean, error_message)
- Error message is None on success

#### `get_user_count(db: Session) -> int`
- Returns total number of users in database

---

## Repository Layer - Database Operations

### UserRepository Methods

All operations are static methods returning raw database objects or boolean values.

#### `get_by_id(db, user_id) -> Optional[User]`
#### `get_by_email(db, email) -> Optional[User]`
#### `get_by_username(db, username) -> Optional[User]`
#### `get_all(db, skip=0, limit=100) -> List[User]`
#### `create(db, email, username, password_hash, full_name, role_id, position_id=None) -> User`
#### `update(db, user_id, **kwargs) -> Optional[User]`
#### `delete(db, user_id) -> bool`
#### `check_email_exists(db, email, exclude_user_id=None) -> bool`
#### `check_username_exists(db, username, exclude_user_id=None) -> bool`

---

## Security Features

### 1. No Password Exposure
- Password hash never returned in any response
- Separate password update endpoint required
- Password field excluded from Pydantic schemas

### 2. Role-Based Authorization
- Every endpoint checks user roles
- Role information stored in JWT token
- Role cannot be elevated via user update endpoints

### 3. JWT Validation
- All endpoints require valid JWT token
- Token includes expiration time
- Invalid/expired tokens return 401

### 4. Duplicate Prevention
- Email uniqueness enforced at database level
- Username uniqueness enforced at database level
- Update endpoint checks uniqueness excluding current user

### 5. Data Isolation
- Non-admin users can only see their own data
- Non-admin users can only modify their own profile
- Admin users have full access

---

## Error Handling

### HTTP Status Codes

| Code | Scenario |
|------|----------|
| **200** | Successful GET/PUT |
| **201** | Successful POST (not used in CRUD, only in registration) |
| **204** | Successful DELETE |
| **400** | Duplicate email/username on update |
| **401** | Missing/invalid/expired JWT token |
| **403** | Insufficient permissions (not admin, accessing other's data) |
| **404** | User not found |
| **422** | Invalid request data (Pydantic validation) |

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

Examples:
```json
// 401 - No authentication
{"detail": "Not authenticated"}

// 403 - Insufficient permissions
{"detail": "Only administrators can perform this action"}
{"detail": "You do not have permission to access this user's data"}

// 404 - Not found
{"detail": "User not found"}

// 400 - Duplicate email
{"detail": "Email already in use by another user"}
```

---

## Testing Examples

### Test 1: Admin Lists All Users
```bash
ADMIN_TOKEN="..."
curl -X GET http://127.0.0.1:8000/users \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Response: 200 with list of all users
```

### Test 2: User Accesses Their Own Profile
```bash
USER_TOKEN="..."  # user_id=2
curl -X GET http://127.0.0.1:8000/users/2 \
  -H "Authorization: Bearer $USER_TOKEN"
# Response: 200 with user data
```

### Test 3: User Tries to Access Another User's Profile
```bash
USER_TOKEN="..."  # user_id=2
curl -X GET http://127.0.0.1:8000/users/3 \
  -H "Authorization: Bearer $USER_TOKEN"
# Response: 403 Forbidden
```

### Test 4: User Updates Their Own Profile
```bash
USER_TOKEN="..."  # user_id=2
curl -X PUT http://127.0.0.1:8000/users/2 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{"full_name": "Updated Name"}'
# Response: 200 with updated user data
```

### Test 5: Non-Admin Tries to Delete User
```bash
USER_TOKEN="..."  # not admin
curl -X DELETE http://127.0.0.1:8000/users/1 \
  -H "Authorization: Bearer $USER_TOKEN"
# Response: 403 Forbidden
```

### Test 6: Admin Deletes User
```bash
ADMIN_TOKEN="..."
curl -X DELETE http://127.0.0.1:8000/users/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# Response: 204 No Content
```

### Test 7: Unauthenticated Access
```bash
curl -X GET http://127.0.0.1:8000/users/2
# Response: 401 Unauthorized
```

---

## Files Modified/Created

### New Files Created

1. **app/repositories/user_repository.py**
   - Repository layer for database operations
   - 193 lines
   - Static methods for CRUD operations
   - Utility methods for duplicate checking with exclusion support

2. **app/services/user_service.py**
   - Service layer for business logic
   - 173 lines
   - Methods for user CRUD with validation
   - Role enrichment for all user data
   - Error handling with error messages

3. **app/api/user_router.py**
   - User management endpoints
   - 315 lines
   - 4 main CRUD endpoints + 1 convenience endpoint
   - Complete authorization implementation
   - Comprehensive error handling
   - Full documentation strings

### Files Modified

1. **app/schemas/auth.py**
   - Added `UserResponse`: Response model without password
   - Added `UserUpdateRequest`: Update request validation
   - Added `UserListResponse`: List response with pagination
   - Added datetime import for timestamp fields

2. **app/main.py**
   - Registered user_router in FastAPI app
   - Added import for user_router

---

## Architecture Benefits

### 1. Testability
- Each layer can be tested independently
- Service layer logic can be tested without HTTP
- Repository layer can be tested without service logic

### 2. Maintainability
- Clear separation of concerns
- Easy to locate and modify functionality
- Changes in one layer don't affect others

### 3. Reusability
- Service methods can be called from other routers
- Repository methods can be used by other services
- Schemas can be reused across endpoints

### 4. Security
- Authorization centralized in router layer
- Validation centralized in service layer
- Database operations isolated in repository layer

### 5. Scalability
- Can add caching at service layer
- Can add logging at any layer
- Can swap repository implementation without affecting services

---

## Future Enhancements

1. **Password Management**
   - Separate PUT /users/{id}/password endpoint
   - Require current password for security
   - Password reset functionality

2. **User Admin Features**
   - PATCH /users/{id}/role endpoint (admin only)
   - PATCH /users/{id}/active endpoint (admin only)
   - User creation endpoint for admins

3. **Filtering & Sorting**
   - GET /users with filtering by role, status
   - GET /users with sorting by created_at, username
   - Full-text search support

4. **Pagination Enhancement**
   - Total count in list response
   - Next/previous page links
   - Cursor-based pagination option

5. **Audit Logging**
   - Log who modified user data and when
   - Audit trail for administrative actions
   - Change history endpoint

6. **Soft Deletes**
   - Mark users as deleted instead of hard delete
   - Recover deleted users (admin only)
   - Permanent deletion option

---

**Status**: ✅ Production Ready
**Version**: 1.0.0
**Last Updated**: March 17, 2026
