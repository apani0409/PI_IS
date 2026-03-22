# Authentication System Documentation

## Overview

This document describes the manual JWT-based authentication system implemented for the Administrative Workload Management System backend using FastAPI, passlib (bcrypt), and python-jose.

## Architecture

The authentication system follows a layered architecture:

```
API Layer (app/api/auth_router.py)
    ↓ (receives requests)
Service Layer (app/services/auth_service.py)
    ↓ (business logic)
Core Security (app/core/security.py)
    ↓ (cryptographic operations)
Database (SQLAlchemy models)
```

### Components

#### 1. Core Security Module (`app/core/security.py`)
**Responsibilities:**
- Password hashing and verification using bcrypt
- JWT token creation and validation
- FastAPI security dependencies for protecting endpoints

**Key Functions:**
- `hash_password(password: str) -> str`: Hash plain text passwords using bcrypt
- `verify_password(plain_password: str, hashed_password: str) -> bool`: Verify passwords
- `create_access_token(data: dict, expires_delta: Optional[timedelta]) -> str`: Generate JWT tokens
- `verify_token(token: str) -> Optional[dict]`: Decode and validate JWT tokens
- `get_current_user(credentials: HTTPAuthCredentials) -> dict`: FastAPI dependency for extracting current user
- `require_admin(current_user: dict) -> dict`: FastAPI dependency requiring admin role

#### 2. Authentication Service (`app/services/auth_service.py`)
**Responsibilities:**
- Business logic for authentication operations
- User lookup and validation
- Token payload creation

**Key Methods:**
- `authenticate_user(db, email, password) -> Optional[UserLoginResponse]`: Authenticate user credentials
- `get_user_by_id(db, user_id) -> Optional[dict]`: Retrieve user with role information
- `create_token_data(...) -> TokenData`: Create JWT payload

#### 3. Authentication Schemas (`app/schemas/auth.py`)
**Pydantic models for request/response validation:**
- `LoginRequest`: email, password
- `TokenResponse`: access_token, token_type, user info
- `UserTokenResponse`: User data in token
- `TokenData`: JWT payload structure
- `CurrentUserResponse`: Full user information including position

#### 4. Authentication Router (`app/api/auth_router.py`)
**Endpoints:**
- `POST /auth/login`: Authenticate and get JWT token
- `GET /auth/me`: Get current user information (requires token)

---

## Usage Guide

### 1. User Login

**Endpoint:** `POST /auth/login`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Success Response (200 OK):**
```json
{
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
```

**Error Responses:**
- `401 Unauthorized`: Invalid email or password
- `422 Unprocessable Entity`: Invalid request format

### 2. Get Current User

**Endpoint:** `GET /auth/me`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "john.doe",
  "full_name": "John Doe",
  "is_active": true,
  "role_id": 2,
  "role_name": "user",
  "position_id": 5
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or expired token
- `404 Not Found`: User not found

---

## Token Structure

### JWT Payload
```json
{
  "user_id": 1,
  "email": "user@example.com",
  "role_id": 2,
  "role_name": "user",
  "exp": 1234567890,
  "iat": 1234567800
}
```

### Configuration
Token expiration is configurable via environment variable:
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Default is 30 minutes

### Algorithm
- Encoding: HS256 (HMAC with SHA-256)
- Secret Key: From environment variable `SECRET_KEY`

---

## Protecting Endpoints

### Using FastAPI Dependencies

#### Option 1: Require Authentication Only
```python
from app.core.security import get_current_user

@app.get("/protected")
async def protected_endpoint(current_user: dict = Depends(get_current_user)):
    return {"user_id": current_user["user_id"]}
```

#### Option 2: Require Admin Role
```python
from app.core.security import require_admin

@app.delete("/admin/users/{user_id}")
async def delete_user(user_id: int, admin: dict = Depends(require_admin)):
    # Only users with admin role can access this
    return {"message": f"User {user_id} deleted"}
```

#### Option 3: Custom Role Requirements
```python
from app.core.security import get_current_user
from fastapi import HTTPException, status

@app.post("/manager/workloads")
async def create_workload(current_user: dict = Depends(get_current_user)):
    if current_user["role_name"] not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager or admin role required"
        )
    # Implementation...
    return {"message": "Workload created"}
```

---

## Security Best Practices

### 1. Password Security
- Passwords are hashed using bcrypt with automatic salting
- Plain text passwords are never stored
- Minimum password length of 6 characters enforced at API level

### 2. Token Security
- Tokens are signed with a secret key (256-bit HMAC key recommended)
- Tokens include expiration time (default: 30 minutes)
- Tokens are stateless - no session storage required
- Token validation is cryptographic - cannot be forged without secret key

### 3. API Security
- CORS is configured to allow only specified origins
- Bearer token must be included in Authorization header
- Credentials must be provided over HTTPS in production

### 4. User Management
- Inactive users cannot authenticate
- Only active users can generate valid tokens
- User role information is embedded in token for authorization checks

---

## Error Handling

### Authentication Errors
| Error | Status | Description |
|-------|--------|-------------|
| Invalid credentials | 401 | Email or password is incorrect |
| Expired token | 401 | Token has expired, user must re-login |
| Invalid token | 401 | Token is malformed or tampered with |
| Missing token | 401 | Authorization header missing |
| Inactive user | 401 | User account is inactive |
| Insufficient permissions | 403 | User lacks required role for endpoint |
| User not found | 404 | User ID in token no longer exists |

### Request Validation Errors
| Error | Status | Description |
|-------|--------|-------------|
| Invalid email format | 422 | Email does not match email format |
| Password too short | 422 | Password less than 6 characters |
| Missing required field | 422 | Required field not provided |

---

## Development & Testing

### Testing Authentication Flow

#### 1. Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

#### 2. Use Token
```bash
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer <token_from_login>"
```

### Environment Variables Required
```
SECRET_KEY=your-256-bit-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## Integration with User Model

The User model must include:
- `email`: Unique email address (used for login)
- `hashed_password`: Bcrypt hashed password
- `username`: Username for display
- `full_name`: User's full name
- `is_active`: Boolean flag for account status
- `role_id`: Foreign key to Role
- `position_id`: Foreign key to Position (NOT NULL)

Example User creation:
```python
from app.core.security import hash_password

new_user = User(
    email="user@example.com",
    username="john.doe",
    full_name="John Doe",
    hashed_password=hash_password("initialpassword123"),
    is_active=True,
    role_id=2,  # Regular user role
    position_id=1
)
```

---

## Next Steps

1. **Create user registration endpoint** (`POST /auth/register`)
   - Validate email uniqueness
   - Hash password
   - Set default role
   - Return user data

2. **Implement refresh token logic** (optional)
   - Separate refresh token endpoint
   - Longer expiration for refresh tokens
   - Token refresh without re-login

3. **Add password reset functionality**
   - Email verification
   - Temporary reset tokens
   - Password update endpoint

4. **Implement audit logging**
   - Log all login attempts
   - Track token generation and validation
   - Monitor failed authentication attempts

5. **Add rate limiting**
   - Limit login attempts per IP
   - Prevent brute force attacks
   - Use libraries like slowapi

---

## Configuration Reference

### `app/core/config.py` Auth Settings
```python
secret_key: str  # JWT signing key
algorithm: str = "HS256"  # Token algorithm
access_token_expire_minutes: int = 30  # Token validity period
```

### `app/models/user.py` User Fields
```python
id: int  # Primary key
email: str  # Unique identifier for login
username: str  # Display name
full_name: str  # User's full name
hashed_password: str  # Bcrypt hashed password
is_active: bool  # Account status
role_id: int  # Role reference (admin, manager, user)
position_id: int  # Position reference (required)
```

---

## Troubleshooting

### Token Validation Fails
- **Check:** Token is not expired
- **Check:** Secret key matches token signing key
- **Check:** Algorithm is correct (HS256)
- **Check:** Token format is valid JWT (3 parts separated by dots)

### User Cannot Login
- **Check:** Email exists in database
- **Check:** Password is correct
- **Check:** User's `is_active` field is True
- **Check:** User has valid role_id

### 401 Unauthorized on Protected Endpoint
- **Check:** Authorization header is present
- **Check:** Header format is "Bearer <token>"
- **Check:** Token is valid (not expired, not tampered)
- **Check:** User still exists in database

### 403 Forbidden on Admin Endpoint
- **Check:** User's role matches endpoint requirement
- **Check:** Token contains correct role_name
- **Check:** Role exists in database
