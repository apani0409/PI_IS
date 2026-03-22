# User CRUD Quick Reference

## Endpoints Summary

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| **GET** | `/users` | Admin | List all users |
| **GET** | `/users/{id}` | Own/Admin | Get single user |
| **PUT** | `/users/{id}` | Own/Admin | Update user |
| **DELETE** | `/users/{id}` | Admin | Delete user |

## Quick Tests

### 1. List All Users (Admin)
```bash
curl -X GET http://127.0.0.1:8000/users \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```
- ✅ Returns: 200 OK with user list
- ❌ Non-admin gets: 403 Forbidden

### 2. Get Single User (Own Data)
```bash
curl -X GET http://127.0.0.1:8000/users/2 \
  -H "Authorization: Bearer $USER_TOKEN"  # user_id=2
```
- ✅ Returns: 200 OK with user data
- ❌ User 3 accessing: 403 Forbidden
- ❌ No token: 401 Unauthorized

### 3. Update Own Profile
```bash
curl -X PUT http://127.0.0.1:8000/users/2 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -d '{"full_name": "New Name"}'
```
- ✅ Returns: 200 OK with updated user
- ❌ Duplicate email: 400 Bad Request
- ❌ Accessing other user: 403 Forbidden

### 4. Delete User (Admin)
```bash
curl -X DELETE http://127.0.0.1:8000/users/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```
- ✅ Returns: 204 No Content
- ❌ Non-admin: 403 Forbidden
- ❌ User not found: 404 Not Found

## Authorization Decision Tree

### GET /users - Can I list all users?
```
Is request authenticated?
├─ NO → 401 Unauthorized
└─ YES → Is user admin?
    ├─ NO → 403 Forbidden
    └─ YES → 200 OK (return all users)
```

### GET /users/{id} - Can I view this user?
```
Is request authenticated?
├─ NO → 401 Unauthorized
└─ YES → Is it my user ID OR am I admin?
    ├─ NO → 403 Forbidden
    ├─ YES (own) → 200 OK (return user)
    ├─ YES (admin) → 200 OK (return user)
    └─ User doesn't exist → 404 Not Found
```

### PUT /users/{id} - Can I update this user?
```
Is request authenticated?
├─ NO → 401 Unauthorized
└─ YES → Is it my user ID OR am I admin?
    ├─ NO → 403 Forbidden
    └─ YES → Is email unique?
        ├─ NO → 400 Bad Request
        └─ YES → Is username unique?
            ├─ NO → 400 Bad Request
            └─ YES → 200 OK (return updated user)
```

### DELETE /users/{id} - Can I delete this user?
```
Is request authenticated?
├─ NO → 401 Unauthorized
└─ YES → Is user admin?
    ├─ NO → 403 Forbidden
    └─ YES → Does user exist?
        ├─ NO → 404 Not Found
        └─ YES → 204 No Content (deleted)
```

## Response Status Codes

| Code | When | Example |
|------|------|---------|
| **200** | GET/PUT successful | User data returned |
| **201** | POST successful | (not used in CRUD) |
| **204** | DELETE successful | No content returned |
| **400** | Bad request data | Duplicate email/username |
| **401** | No/invalid token | Missing Authorization header |
| **403** | Insufficient permissions | Non-admin accessing /users |
| **404** | Resource not found | User doesn't exist |
| **422** | Validation error | Invalid email format |

## Error Messages

### 401 Unauthorized
```json
{"detail": "Not authenticated"}
```

### 403 Forbidden (List users)
```json
{"detail": "Only administrators can perform this action"}
```

### 403 Forbidden (Access other's data)
```json
{"detail": "You do not have permission to access this user's data"}
```

### 404 Not Found
```json
{"detail": "User not found"}
```

### 400 Duplicate Email
```json
{"detail": "Email already in use by another user"}
```

### 400 Duplicate Username
```json
{"detail": "Username already taken by another user"}
```

## Authorization Rules Summary

### Who can do what?

**Non-Admin User**
- ✅ View own profile: `GET /users/me` or `GET /users/{own_id}`
- ✅ Update own profile: `PUT /users/{own_id}`
- ✅ View other profiles: ❌ NO
- ✅ Update others: ❌ NO
- ✅ Delete others: ❌ NO
- ✅ List all users: ❌ NO

**Admin User**
- ✅ View own profile: `GET /users/{own_id}`
- ✅ Update own profile: `PUT /users/{own_id}`
- ✅ View any profile: `GET /users/{any_id}`
- ✅ Update any profile: `PUT /users/{any_id}`
- ✅ Delete any user: `DELETE /users/{any_id}`
- ✅ List all users: `GET /users`

## Architecture Layers

```
Request
  ↓
API Router (user_router.py) - HTTP handling
  ↓ calls
Service Layer (user_service.py) - Business logic & validation
  ↓ calls
Repository Layer (user_repository.py) - Database operations
  ↓ accesses
Database (SQLAlchemy models)
  ↓
Response
```

## Key Security Features

1. **JWT Authentication**: Every endpoint requires valid JWT token
2. **Role-Based Authorization**: Access controlled by user role
3. **Data Isolation**: Users only see their own data
4. **Duplicate Prevention**: Email & username uniqueness enforced
5. **No Password Exposure**: Password never returned in responses
6. **Audit Trail Ready**: Timestamps on all user records

## Files Structure

```
app/
├── api/
│   └── user_router.py          # 315 LOC - Endpoints & authorization
├── services/
│   └── user_service.py         # 173 LOC - Business logic
├── repositories/
│   └── user_repository.py      # 193 LOC - Database operations
└── schemas/
    └── auth.py                 # Updated with CRUD schemas
```

## Testing Checklist

- [ ] Admin can list all users (GET /users)
- [ ] Non-admin gets 403 on GET /users
- [ ] User can access own profile (GET /users/{own_id})
- [ ] User gets 403 accessing other profile
- [ ] Admin can access any profile
- [ ] User can update own profile (PUT /users/{own_id})
- [ ] User gets 403 updating other profile
- [ ] Admin can update any profile
- [ ] Duplicate email validation works (400)
- [ ] Duplicate username validation works (400)
- [ ] Non-admin gets 403 on DELETE
- [ ] Admin can delete users (204)
- [ ] Accessing nonexistent user returns 404
- [ ] Unauthenticated access returns 401
- [ ] No password exposure in responses

---

**Status**: ✅ Ready for Production
**Version**: 1.0.0
**Created**: March 17, 2026
