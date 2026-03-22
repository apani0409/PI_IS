# Authorization Rules Enforcement - Detailed Explanation

## Overview

This document explains **exactly how** each authorization rule is enforced in the User CRUD endpoints, with code walkthroughs for each scenario.

---

## Table of Contents

1. [GET /users - Admin Only](#get-users---admin-only)
2. [GET /users/{id} - Own Data or Admin](#get-usersid---own-data-or-admin)
3. [PUT /users/{id} - Own Profile or Admin](#put-usersid---own-profile-or-admin)
4. [DELETE /users/{id} - Admin Only](#delete-usersid---admin-only)
5. [Authorization Dependency Flow](#authorization-dependency-flow)

---

## GET /users - Admin Only

### Endpoint Definition

```python
@router.get(
    "",
    response_model=UserListResponse,
    summary="List all users",
)
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: dict = Depends(require_admin),  # ← AUTHORIZATION HERE
    db: Session = Depends(get_db),
) -> UserListResponse:
```

### Authorization Enforcement

**Step 1**: FastAPI calls `require_admin` dependency before executing endpoint

```python
def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    if current_user["role_name"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can perform this action"
        )
    return current_user
```

**Step 2**: If `role_name != "admin"`, immediately return 403 Forbidden

**Step 3**: If admin, continue to endpoint execution

### Authorization Rule: **Only admins can list all users**

| User Type | Allowed | Response |
|-----------|---------|----------|
| Non-admin (role="user") | ❌ No | **403 Forbidden** |
| Admin (role="admin") | ✅ Yes | **200 OK** with user list |
| Unauthenticated | ❌ No | **401 Unauthorized** (from get_current_user) |

### Example Scenarios

**Scenario A: Non-admin trying to list users**
```bash
curl -X GET http://127.0.0.1:8000/users \
  -H "Authorization: Bearer eyJ...user_role..."

# Execution flow:
# 1. get_current_user validates token ✓
# 2. require_admin checks: role_name == "user" != "admin" ✗
# 3. Raises HTTPException(status_code=403)
# 4. Response: 403 Forbidden

{
  "detail": "Only administrators can perform this action"
}
```

**Scenario B: Admin listing users**
```bash
curl -X GET http://127.0.0.1:8000/users \
  -H "Authorization: Bearer eyJ...admin_role..."

# Execution flow:
# 1. get_current_user validates token ✓
# 2. require_admin checks: role_name == "admin" ✓
# 3. Continue to endpoint ✓
# 4. Service layer executes UserService.get_all_users()
# 5. Response: 200 OK with user list
```

---

## GET /users/{id} - Own Data or Admin

### Endpoint Definition

```python
@router.get("/{user_id}")
async def get_user(
    user_id: int = Path(..., gt=0),
    current_user: dict = Depends(get_current_user),  # ← AUTHENTICATION (NOT AUTHORIZATION YET)
    db: Session = Depends(get_db),
) -> UserResponse:
    # Authorization happens here ↓
    check_user_access(user_id, current_user)
    
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(**user)
```

### Authorization Enforcement

**Step 1**: FastAPI calls `get_current_user` dependency

```python
def get_current_user(credentials: HTTPAuthCredentials = Depends(HTTPBearer())) -> dict:
    token = credentials.credentials
    payload = verify_token(token)
    # Returns {"user_id": 2, "email": "...", "role_id": 1, "role_name": "user"}
```

**Step 2**: Inside endpoint, call `check_user_access(user_id, current_user)`

```python
def check_user_access(user_id: int, current_user: dict) -> None:
    # Allow if:
    # - User accessing their own data: current_user["user_id"] == user_id
    # - OR User is admin: current_user["role_name"] == "admin"
    
    if current_user.get("user_id") != user_id and current_user.get("role_name") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this user's data"
        )
```

**Step 3**: If checks pass, continue to retrieve user data

### Authorization Rule: **User can access their own data, admins can access any user**

| Scenario | Rule Check | Result |
|----------|-----------|--------|
| User 2 accessing user 2 | `2 == 2` ✓ | **200 OK** |
| User 2 accessing user 3 | `2 == 3` ✗ AND `user != admin` ✗ | **403 Forbidden** |
| Admin accessing user 2 | `role == "admin"` ✓ | **200 OK** |
| Admin accessing user 3 | `role == "admin"` ✓ | **200 OK** |
| User accessing nonexistent | Passes check | **404 Not Found** |

### Example Scenarios

**Scenario A: User 2 accessing their own data (ALLOWED)**
```bash
# Token contains: user_id=2, role_name="user"
curl -X GET http://127.0.0.1:8000/users/2 \
  -H "Authorization: Bearer eyJ...user_2..."

# Execution flow:
# 1. get_current_user validates token, extracts {user_id: 2, role_name: "user"}
# 2. check_user_access(2, {user_id: 2, role_name: "user"})
#    - Check: 2 == 2? YES ✓
#    - Authorization passes ✓
# 3. Fetch user 2 from database
# 4. Response: 200 OK with user data
```

**Scenario B: User 2 accessing user 3 (DENIED)**
```bash
# Token contains: user_id=2, role_name="user"
curl -X GET http://127.0.0.1:8000/users/3 \
  -H "Authorization: Bearer eyJ...user_2..."

# Execution flow:
# 1. get_current_user validates token, extracts {user_id: 2, role_name: "user"}
# 2. check_user_access(3, {user_id: 2, role_name: "user"})
#    - Check: 2 == 3? NO ✗
#    - Check: role == "admin"? NO ✗
#    - Authorization fails ✗
# 3. Raises HTTPException(403)
# 4. Response: 403 Forbidden

{
  "detail": "You do not have permission to access this user's data"
}
```

**Scenario C: Admin accessing user 3 (ALLOWED)**
```bash
# Token contains: user_id=5, role_name="admin"
curl -X GET http://127.0.0.1:8000/users/3 \
  -H "Authorization: Bearer eyJ...admin..."

# Execution flow:
# 1. get_current_user validates token, extracts {user_id: 5, role_name: "admin"}
# 2. check_user_access(3, {user_id: 5, role_name: "admin"})
#    - Check: 5 == 3? NO ✗
#    - Check: role == "admin"? YES ✓
#    - Authorization passes ✓
# 3. Fetch user 3 from database
# 4. Response: 200 OK with user data
```

---

## PUT /users/{id} - Own Profile or Admin

### Endpoint Definition

```python
@router.put("/{user_id}")
async def update_user(
    user_id: int = Path(..., gt=0),
    update_data: UserUpdateRequest = None,
    current_user: dict = Depends(get_current_user),  # ← AUTHENTICATION
    db: Session = Depends(get_db),
) -> UserResponse:
    # Authorization happens here ↓
    check_user_access(user_id, current_user)
    
    # Service layer validation happens here (duplicate email/username)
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
            raise HTTPException(status_code=400, detail=error)  # Duplicate
        else:
            raise HTTPException(status_code=404, detail=error)  # Not found
    
    return UserResponse(**updated_user)
```

### Authorization Enforcement

**Step 1**: Authenticate with `get_current_user`

**Step 2**: Check access with `check_user_access(user_id, current_user)` (same logic as GET)

**Step 3**: Service layer validates business rules (duplicates)

```python
@staticmethod
def update_user(db, user_id, email=None, username=None, full_name=None, position_id=None):
    # Check email uniqueness (excluding current user)
    if email:
        if UserRepository.check_email_exists(db, email, exclude_user_id=user_id):
            return None, "Email already in use by another user"
    
    # Check username uniqueness (excluding current user)
    if username:
        if UserRepository.check_username_exists(db, username, exclude_user_id=user_id):
            return None, "Username already taken by another user"
    
    # Update allowed fields only
    updated_user = UserRepository.update(db, user_id, **update_data)
    return updated_user, None
```

### Authorization Rule: **User can update own profile, admins can update any user. Password updates NOT allowed.**

| Scenario | Access Check | Validation Check | Result |
|----------|--------------|------------------|--------|
| User 2 updating user 2 | ✓ (own) | Validate duplicates | **200 OK** |
| User 2 updating user 3 | ✗ | N/A | **403 Forbidden** |
| User 2 using taken email | ✓ (own) | ✗ (duplicate) | **400 Bad Request** |
| Admin updating user 3 | ✓ (admin) | Validate duplicates | **200 OK** |

### Example Scenarios

**Scenario A: User 2 updating their own profile (ALLOWED)**
```bash
# Token contains: user_id=2, role_name="user"
curl -X PUT http://127.0.0.1:8000/users/2 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ...user_2..." \
  -d '{"full_name": "New Name"}'

# Execution flow:
# 1. get_current_user validates token
# 2. check_user_access(2, {user_id: 2, role_name: "user"})
#    - 2 == 2? YES ✓
# 3. UserService.update_user(user_id=2, full_name="New Name")
#    - Check email not provided, skip
#    - Check username not provided, skip
#    - Update full_name field ✓
# 4. Response: 200 OK with updated user

{
  "id": 2,
  "email": "charlie@example.com",
  "username": "charlie.brown",
  "full_name": "New Name",  // ← UPDATED
  "is_active": true,
  "role_id": 1,
  "role_name": "user",
  "position_id": null,
  "created_at": "...",
  "updated_at": "..."  // ← UPDATED TIMESTAMP
}
```

**Scenario B: User 2 trying to update user 3 (DENIED)**
```bash
# Token contains: user_id=2, role_name="user"
curl -X PUT http://127.0.0.1:8000/users/3 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ...user_2..." \
  -d '{"full_name": "Hacker"}'

# Execution flow:
# 1. get_current_user validates token
# 2. check_user_access(3, {user_id: 2, role_name: "user"})
#    - 2 == 3? NO ✗
#    - role == "admin"? NO ✗
# 3. Raises HTTPException(403)
# 4. Response: 403 Forbidden

{
  "detail": "You do not have permission to access this user's data"
}
```

**Scenario C: User trying to use another user's email (DENIED)**
```bash
# Token contains: user_id=2, role_name="user"
curl -X PUT http://127.0.0.1:8000/users/2 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ...user_2..." \
  -d '{"email": "david@example.com"}'  // david@example.com is user 3's email

# Execution flow:
# 1. get_current_user validates token
# 2. check_user_access(2, {user_id: 2, role_name: "user"})
#    - 2 == 2? YES ✓ (access check passes)
# 3. UserService.update_user(user_id=2, email="david@example.com")
#    - Check: Does email exist? YES (belongs to user 3)
#    - Is user_id different? YES (2 != 3)
#    - Duplicate check fails ✗
#    - Return error: "Email already in use by another user"
# 4. Endpoint raises HTTPException(400, detail=error)
# 5. Response: 400 Bad Request

{
  "detail": "Email already in use by another user"
}
```

**Scenario D: Admin updating user 3 (ALLOWED)**
```bash
# Token contains: user_id=5, role_name="admin"
curl -X PUT http://127.0.0.1:8000/users/3 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ...admin..." \
  -d '{"full_name": "Admin Updated Name"}'

# Execution flow:
# 1. get_current_user validates token
# 2. check_user_access(3, {user_id: 5, role_name: "admin"})
#    - 5 == 3? NO ✗
#    - role == "admin"? YES ✓
# 3. UserService.update_user(user_id=3, full_name="Admin Updated Name")
#    - Validation passes
# 4. Response: 200 OK with updated user
```

---

## DELETE /users/{id} - Admin Only

### Endpoint Definition

```python
@router.delete("/{user_id}")
async def delete_user(
    user_id: int = Path(..., gt=0),
    current_user: dict = Depends(require_admin),  # ← AUTHORIZATION HERE
    db: Session = Depends(get_db),
) -> None:
    success, error = UserService.delete_user(db, user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail=error)
```

### Authorization Enforcement

**Step 1**: FastAPI calls `require_admin` dependency (same as GET /users)

**Step 2**: If not admin, return 403 Forbidden immediately

**Step 3**: If admin, proceed to delete user

### Authorization Rule: **Only admins can delete users**

| User Type | Allowed | Response |
|-----------|---------|----------|
| Non-admin | ❌ No | **403 Forbidden** |
| Admin | ✅ Yes | **204 No Content** |
| Unauthenticated | ❌ No | **401 Unauthorized** |

### Example Scenarios

**Scenario A: Non-admin trying to delete user (DENIED)**
```bash
# Token contains: user_id=2, role_name="user"
curl -X DELETE http://127.0.0.1:8000/users/1 \
  -H "Authorization: Bearer eyJ...user_2..."

# Execution flow:
# 1. get_current_user validates token
# 2. require_admin checks: role_name == "user" != "admin" ✗
# 3. Raises HTTPException(403)
# 4. Response: 403 Forbidden

{
  "detail": "Only administrators can perform this action"
}
```

**Scenario B: Admin deleting user (ALLOWED)**
```bash
# Token contains: user_id=5, role_name="admin"
curl -X DELETE http://127.0.0.1:8000/users/1 \
  -H "Authorization: Bearer eyJ...admin..."

# Execution flow:
# 1. get_current_user validates token
# 2. require_admin checks: role_name == "admin" ✓
# 3. UserService.delete_user(db, user_id=1)
#    - UserRepository.delete(db, 1) returns True ✓
# 4. Response: 204 No Content (no body)
```

**Scenario C: Admin deleting nonexistent user (NOT FOUND)**
```bash
# Token contains: user_id=5, role_name="admin"
curl -X DELETE http://127.0.0.1:8000/users/999 \
  -H "Authorization: Bearer eyJ...admin..."

# Execution flow:
# 1. get_current_user validates token
# 2. require_admin checks: role_name == "admin" ✓
# 3. UserService.delete_user(db, user_id=999)
#    - UserRepository.delete(db, 999) returns False (user not found)
#    - Returns (False, "User not found")
# 4. Endpoint raises HTTPException(404, detail="User not found")
# 5. Response: 404 Not Found

{
  "detail": "User not found"
}
```

---

## Authorization Dependency Flow

### Complete Flow Diagram

```
HTTP Request with Bearer Token
    ↓
FastAPI Route Matching
    ↓
Dependency Resolution (Depends())
    ↓
    ├─→ get_current_user (all endpoints)
    │   ├─→ Extract token from Authorization header
    │   ├─→ Call verify_token(token)
    │   ├─→ If invalid/expired: raise 401
    │   ├─→ Extract claims: user_id, email, role_id, role_name
    │   └─→ Return {user_id, email, role_id, role_name}
    │
    ├─→ require_admin (GET /users, DELETE)
    │   ├─→ Receive current_user from get_current_user
    │   ├─→ Check: role_name == "admin"?
    │   ├─→ If NO: raise 403 Forbidden
    │   └─→ If YES: return current_user
    │
    └─→ DB Session (all endpoints)
        └─→ Return SQLAlchemy session
    ↓
Endpoint Execution
    ↓
    ├─→ (Optional) check_user_access(user_id, current_user)
    │   ├─→ Check: user_id == current_user.user_id OR role_name == "admin"?
    │   ├─→ If NO: raise 403 Forbidden
    │   └─→ If YES: continue
    │
    ├─→ Service layer execution
    │   ├─→ Validate business rules (duplicates, etc.)
    │   └─→ Execute database operations
    │
    └─→ Response
        ├─→ 200/201/204 on success
        └─→ 400/403/404/422 on error
```

### Token Validation Flow

```python
def get_current_user(credentials: HTTPAuthCredentials = Depends(HTTPBearer())) -> dict:
    # Step 1: Extract token from "Authorization: Bearer <token>"
    token = credentials.credentials  # HTTPBearer() handles extraction
    
    # Step 2: Verify and decode token
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401)  # Invalid or expired
    
    # Step 3: Extract required claims
    user_id = payload.get("user_id")
    email = payload.get("email")
    role_id = payload.get("role_id")
    role_name = payload.get("role_name")
    
    # Step 4: Validate all claims present
    if not all([user_id, email, role_id, role_name]):
        raise HTTPException(status_code=401)  # Missing claims
    
    # Step 5: Return user dict for dependency injection
    return {
        "user_id": user_id,
        "email": email,
        "role_id": role_id,
        "role_name": role_name,
    }
```

---

## Summary Table

### Authorization Enforcement by Endpoint

| Endpoint | Auth Method | Check | Role Check | Access Check | Result if Fail |
|----------|-------------|-------|-----------|--------------|---|
| **GET /users** | Dependency | `require_admin()` | `role == "admin"` | N/A | 403 |
| **GET /users/{id}** | Inline | `check_user_access()` | `role == "admin"` OR `user_id == param` | Both checked | 403 |
| **PUT /users/{id}** | Inline | `check_user_access()` | `role == "admin"` OR `user_id == param` | Both checked | 403 |
| **DELETE /users/{id}** | Dependency | `require_admin()` | `role == "admin"` | N/A | 403 |

---

**Status**: ✅ Complete
**Version**: 1.0.0
**Last Updated**: March 17, 2026
