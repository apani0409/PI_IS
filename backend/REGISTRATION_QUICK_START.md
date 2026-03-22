# Registration Quick Start

## 🚀 Register a New User

### Endpoint
```
POST /auth/register
Content-Type: application/json
```

### Request
```json
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "username": "john.doe",
  "full_name": "John Doe"
}
```

### Response (201 Created)
```json
{
  "id": 2,
  "email": "user@example.com",
  "username": "john.doe",
  "full_name": "John Doe",
  "role_id": 2,
  "role_name": "user",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## Test with curl

### Register
```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "MyPassword123",
    "username": "john.doe",
    "full_name": "John Doe"
  }'
```

### Use Token Immediately
```bash
# Copy access_token from response
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Get user info
curl -X GET http://127.0.0.1:8000/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

## Password Requirements

✅ **Must:**
- Be at least 8 characters long
- Contain at least one letter (a-z or A-Z)
- Contain at least one number (0-9)

❌ **Invalid Examples:**
- `pass` - Too short
- `password` - No numbers
- `12345678` - No letters
- `short1` - Too short

✅ **Valid Examples:**
- `MyPassword123`
- `SecurePass456`
- `Test1Pass`

## Field Requirements

| Field | Min | Max | Required | Notes |
|-------|-----|-----|----------|-------|
| email | - | - | Yes | Must be unique, valid email format |
| password | 8 | - | Yes | Must have letters + numbers |
| username | 3 | 100 | Yes | Must be unique |
| full_name | 2 | 255 | Yes | User's display name |
| role_name | - | - | No | Default: "user" |

## Error Responses

**Email Already Exists (400)**
```json
{
  "detail": "Email already registered"
}
```

**Username Taken (400)**
```json
{
  "detail": "Username already taken"
}
```

**Invalid Password (422)**
```json
{
  "detail": "Password must be at least 8 characters long"
}
```

**Missing Numbers (422)**
```json
{
  "detail": "Password must contain at least one number"
}
```

## Auto-Login Feature

✅ Registration includes automatic login:
- User receives JWT token immediately
- Can access protected endpoints right away
- No need to login after registration
- Token valid for 30 minutes

```bash
# After registration, token can be used immediately
curl -X GET http://127.0.0.1:8000/auth/me \
  -H "Authorization: Bearer <access_token_from_registration>"
```

## Registration vs Login

| Feature | Register | Login |
|---------|----------|-------|
| Endpoint | POST /auth/register | POST /auth/login |
| Creates Account | Yes | No |
| Returns Token | Yes | Yes |
| Status Code | 201 | 200 |
| Auto-Login | Yes | N/A |
| Email Needed | Yes | Yes |
| Password Needed | New | Existing |

## Workflow

```
1. User fills registration form
   ↓
2. POST /auth/register with form data
   ↓
3. Server validates password strength
   ↓
4. Server checks email uniqueness
   ↓
5. Server checks username uniqueness
   ↓
6. Server hashes password (bcrypt)
   ↓
7. Server creates user in database
   ↓
8. Server generates JWT token
   ↓
9. Return user info + token (201 Created)
   ↓
10. User can immediately call protected endpoints
```

## View API Documentation

Visit `http://127.0.0.1:8000/docs` to:
- See the registration endpoint
- Test it interactively
- View request/response examples
- See error codes

---

## Common Issues

### Email Already Registered
**Problem:** Getting 400 error about duplicate email
**Solution:** Use a different email address

### Username Taken
**Problem:** Getting 400 error about username
**Solution:** Use a different username

### Password Too Short
**Problem:** Getting 422 with "8 characters"
**Solution:** Use password with 8+ characters

### No Letters in Password
**Problem:** Getting 422 with "must contain letters"
**Solution:** Add letters (a-z or A-Z) to password

### No Numbers in Password
**Problem:** Getting 422 with "must contain numbers"
**Solution:** Add numbers (0-9) to password

---

## Implementation Files

### Schemas
- `app/schemas/auth.py` - `RegisterRequest`, `RegisterResponse`

### Business Logic
- `app/services/auth_service.py` - `register_user()` method

### API Endpoint
- `app/api/auth_router.py` - `POST /auth/register` endpoint

---

## Key Functions Used

```python
# Password hashing
from app.core.security import hash_password

# User registration
from app.services.auth_service import AuthService
user, error = AuthService.register_user(...)

# Token generation
from app.core.security import create_access_token
token = create_access_token(data=...)
```

---

**Status:** ✅ Production Ready
**Version:** 1.0.0
**Last Updated:** March 17, 2026
