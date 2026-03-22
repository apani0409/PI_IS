# Authentication Implementation Quick Reference

## Project Structure

```
app/
├── api/
│   └── auth_router.py          # Login and current user endpoints
├── core/
│   ├── config.py               # Configuration (secret_key, algorithm, etc)
│   └── security.py             # Password hashing, JWT tokens, FastAPI dependencies
├── services/
│   └── auth_service.py         # Business logic (authenticate_user, etc)
├── schemas/
│   └── auth.py                 # Pydantic models (LoginRequest, TokenResponse, etc)
├── models/
│   └── user.py                 # User and Role models
└── main.py                     # FastAPI app with auth router included
```

## Quick Setup Checklist

- [x] Create `app/core/security.py` with password hashing and JWT functions
- [x] Create `app/services/auth_service.py` with authentication business logic
- [x] Create `app/schemas/auth.py` with login/response validation models
- [x] Create `app/api/auth_router.py` with `/auth/login` and `/auth/me` endpoints
- [x] Update `app/main.py` to include auth router
- [x] Create `AUTHENTICATION_GUIDE.md` documentation

## Environment Variables Required

```bash
# .env file
SECRET_KEY=your-super-secret-key-with-at-least-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Database Seeding

Before testing, create users in database:

```python
from app.core.security import hash_password
from app.models.user import User, Role
from app.db.session import SessionLocal

db = SessionLocal()

# Create roles
admin_role = Role(id=1, name="admin", description="Administrator")
user_role = Role(id=2, name="user", description="Regular user")
db.add(admin_role)
db.add(user_role)
db.commit()

# Create admin user
admin = User(
    email="admin@example.com",
    username="admin",
    full_name="Admin User",
    hashed_password=hash_password("admin123"),
    is_active=True,
    role_id=1,
    position_id=1
)
db.add(admin)
db.commit()
```

## Testing Endpoints

### 1. Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "admin123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "admin@example.com",
    "username": "admin",
    "full_name": "Admin User",
    "role_id": 1,
    "role_name": "admin"
  }
}
```

### 2. Get Current User
```bash
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer eyJhbGc..."
```

**Response:**
```json
{
  "id": 1,
  "email": "admin@example.com",
  "username": "admin",
  "full_name": "Admin User",
  "is_active": true,
  "role_id": 1,
  "role_name": "admin",
  "position_id": 1
}
```

## Protecting Endpoints

### Get Current User in Route Handler
```python
from fastapi import APIRouter, Depends
from app.core.security import get_current_user

router = APIRouter()

@router.get("/protected")
async def protected_route(current_user: dict = Depends(get_current_user)):
    # current_user contains: user_id, email, role_id, role_name
    return {
        "user_id": current_user["user_id"],
        "email": current_user["email"],
        "role": current_user["role_name"]
    }
```

### Require Admin Role
```python
from app.core.security import require_admin

@router.delete("/admin/users/{user_id}")
async def delete_user(user_id: int, admin: dict = Depends(require_admin)):
    # Only admins can access this
    return {"message": f"User {user_id} deleted"}
```

## Key Functions Reference

### Security Module (`app/core/security.py`)

```python
# Hash a password
hashed = hash_password("mypassword")

# Verify a password
is_correct = verify_password("mypassword", hashed)

# Create a JWT token
token = create_access_token(
    data={"user_id": 1, "email": "user@example.com"},
    expires_delta=timedelta(minutes=30)
)

# Validate a JWT token
payload = verify_token(token)  # Returns dict with claims or None

# FastAPI dependency to get current user
@app.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

# FastAPI dependency to require admin
@app.delete("/admin/resource")
async def admin_only(admin: dict = Depends(require_admin)):
    return {"message": "Admin action"}
```

### Auth Service (`app/services/auth_service.py`)

```python
# Authenticate user by email/password
user = AuthService.authenticate_user(db, "user@example.com", "password")

# Get user by ID with role info
user_data = AuthService.get_user_by_id(db, user_id=1)

# Create token payload
token_data = AuthService.create_token_data(
    user_id=1,
    email="user@example.com",
    role_id=2,
    role_name="user"
)
```

## Current Implementation Status

| Component | Status | Location |
|-----------|--------|----------|
| Password hashing | ✅ Complete | `app/core/security.py` |
| JWT tokens | ✅ Complete | `app/core/security.py` |
| FastAPI dependencies | ✅ Complete | `app/core/security.py` |
| Login endpoint | ✅ Complete | `app/api/auth_router.py` |
| Current user endpoint | ✅ Complete | `app/api/auth_router.py` |
| Auth service | ✅ Complete | `app/services/auth_service.py` |
| Schemas | ✅ Complete | `app/schemas/auth.py` |
| Main app integration | ✅ Complete | `app/main.py` |
| Documentation | ✅ Complete | `AUTHENTICATION_GUIDE.md` |

## Next Steps in Development

1. **User Registration Endpoint**
   - Create `POST /auth/register`
   - Validate email not already used
   - Create user with hashed password
   - Return token automatically

2. **Password Reset**
   - Create `POST /auth/forgot-password`
   - Create `POST /auth/reset-password`
   - Use temporary reset tokens

3. **Refresh Tokens** (Optional)
   - Implement separate refresh token with longer expiration
   - Create `POST /auth/refresh` endpoint
   - Allow getting new access token without re-login

4. **CRUD Endpoints** for All Models
   - Users
   - Roles
   - Areas
   - Departments
   - Sections
   - Units
   - Positions
   - Functions
   - Workloads
   - Rest Times

## Error Messages

| Scenario | HTTP Status | Error Message |
|----------|------------|---------------|
| Invalid email/password | 401 | "Invalid email or password" |
| Token expired | 401 | "Invalid or expired token" |
| Missing Authorization header | 401 | "Invalid or expired token" |
| Non-admin accessing admin endpoint | 403 | "Admin role required for this operation" |
| Email validation failed | 422 | "Invalid email format" |
| Password too short | 422 | "Ensure this value has at least 6 characters" |

## Security Reminders

✅ Passwords hashed with bcrypt (salted automatically)
✅ JWT tokens signed with secret key
✅ Token expiration enforced
✅ Role-based access control implemented
✅ Inactive users cannot authenticate
✅ Token payload validated on every request

⚠️ Never commit SECRET_KEY to version control
⚠️ Use HTTPS in production
⚠️ Rotate SECRET_KEY periodically
⚠️ Monitor failed login attempts
⚠️ Implement rate limiting on login endpoint
