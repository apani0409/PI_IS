# Complete Authentication System Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          CLIENT (Vue 3 Frontend)                        │
│                                                                         │
│  1. User enters email/password                                         │
│  2. Makes POST /auth/login request                                    │
│  3. Receives JWT token and user info                                  │
│  4. Stores token (localStorage/sessionStorage)                        │
│  5. Includes token in Authorization header for API calls             │
└────────────────────────┬────────────────────────────────────────────────┘
                         │
                         │ HTTP Request
                         │ Authorization: Bearer <JWT>
                         ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                         FASTAPI APPLICATION                            │
│                     (app/main.py - Port 8000)                         │
│                                                                         │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │                    CORS Middleware                               │ │
│ │  allow_origins: ["http://localhost:5173", ...]                 │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                              ↓                                        │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │            Request Router (app/api/auth_router.py)              │ │
│ │                                                                  │ │
│ │  Route 1: POST /auth/login                                      │ │
│ │  ├─ Request: LoginRequest {email, password}                    │ │
│ │  ├─ Response: TokenResponse {access_token, user}               │ │
│ │  ├─ Status: 200 (OK) / 401 (Invalid) / 422 (Invalid format)    │ │
│ │  └─ Logic: Call AuthService.authenticate_user()               │ │
│ │                                                                  │ │
│ │  Route 2: GET /auth/me                                          │ │
│ │  ├─ Requires: Authorization: Bearer <token>                    │ │
│ │  ├─ Response: CurrentUserResponse                              │ │
│ │  ├─ Status: 200 (OK) / 401 (Invalid) / 404 (User not found)   │ │
│ │  └─ Logic: Call get_current_user() dependency                 │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                              ↓                                        │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │         FastAPI Dependency Injection Layer                       │ │
│ │          (app/core/security.py)                                  │ │
│ │                                                                  │ │
│ │  get_current_user(credentials: HTTPAuthCredentials)             │ │
│ │  ├─ Extract token from Authorization header                    │ │
│ │  ├─ Call verify_token()                                         │ │
│ │  ├─ Return: {user_id, email, role_id, role_name}              │ │
│ │  └─ Raises: 401 if invalid                                     │ │
│ │                                                                  │ │
│ │  require_admin(current_user: dict)                              │ │
│ │  ├─ Check if role_name == "admin"                              │ │
│ │  └─ Raises: 403 if not admin                                   │ │
│ │                                                                  │ │
│ │  HTTPBearer security = HTTPBearer()                             │ │
│ │  ├─ Validates Authorization header format                      │ │
│ │  └─ Extracts Bearer token                                      │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                              ↓                                        │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │         Service Layer (app/services/auth_service.py)            │ │
│ │                                                                  │ │
│ │  AuthService.authenticate_user(db, email, password)            │ │
│ │  ├─ Query: SELECT * FROM users WHERE email = ?                │ │
│ │  ├─ Call: verify_password(plain, hashed)                      │ │
│ │  ├─ Check: user.is_active == True                             │ │
│ │  └─ Return: UserLoginResponse or None                         │ │
│ │                                                                  │ │
│ │  AuthService.get_user_by_id(db, user_id)                       │ │
│ │  ├─ Query: SELECT * FROM users WHERE id = ?                   │ │
│ │  ├─ Query: SELECT * FROM roles WHERE id = ?                   │ │
│ │  └─ Return: User dict with role info                          │ │
│ │                                                                  │ │
│ │  AuthService.create_token_data(...)                            │ │
│ │  └─ Return: TokenData {user_id, email, role_id, role_name}    │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                              ↓                                        │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │          Core Security Module (app/core/security.py)            │ │
│ │                                                                  │ │
│ │  hash_password(password: str) → str                             │ │
│ │  ├─ pwd_context = CryptContext(schemes=["bcrypt"])             │ │
│ │  ├─ Automatic salt generation                                  │ │
│ │  ├─ Work factor: 12 rounds (default)                           │ │
│ │  └─ Returns: $2b$12$... (bcrypt hash)                          │ │
│ │                                                                  │ │
│ │  verify_password(plain: str, hashed: str) → bool               │ │
│ │  ├─ pwd_context.verify(plain, hashed)                          │ │
│ │  ├─ Constant-time comparison                                   │ │
│ │  └─ Returns: True/False                                        │ │
│ │                                                                  │ │
│ │  create_access_token(data: dict) → str                         │ │
│ │  ├─ claims: {...data, exp: <timestamp>}                        │ │
│ │  ├─ jwt.encode(claims, secret_key, algorithm="HS256")          │ │
│ │  └─ Returns: eyJ...                                            │ │
│ │                                                                  │ │
│ │  verify_token(token: str) → Optional[dict]                     │ │
│ │  ├─ jwt.decode(token, secret_key, algorithms=["HS256"])        │ │
│ │  ├─ Validates signature                                        │ │
│ │  ├─ Validates expiration                                       │ │
│ │  └─ Returns: {user_id, email, role_id, role_name, exp}        │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                              ↓                                        │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │         Schema Validation Layer (app/schemas/auth.py)           │ │
│ │                                                                  │ │
│ │  LoginRequest                                                   │ │
│ │  ├─ email: EmailStr (validated format)                         │ │
│ │  └─ password: str (min_length=6)                               │ │
│ │                                                                  │ │
│ │  TokenResponse                                                  │ │
│ │  ├─ access_token: str                                          │ │
│ │  ├─ token_type: str (default: "bearer")                        │ │
│ │  └─ user: UserTokenResponse                                    │ │
│ │                                                                  │ │
│ │  CurrentUserResponse                                            │ │
│ │  ├─ id, email, username, full_name                             │ │
│ │  ├─ is_active, role_id, role_name                              │ │
│ │  └─ position_id                                                │ │
│ │                                                                  │ │
│ │  TokenData (JWT Payload)                                        │ │
│ │  ├─ user_id: int                                               │ │
│ │  ├─ email: str                                                 │ │
│ │  ├─ role_id: int                                               │ │
│ │  └─ role_name: str                                             │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                              ↓                                        │
│ ┌──────────────────────────────────────────────────────────────────┐ │
│ │           Database Layer (SQLAlchemy ORM)                       │ │
│ │                                                                  │ │
│ │  User Table                                                     │ │
│ │  ├─ id (PK)                                                    │ │
│ │  ├─ email (UNIQUE) ← Used for login                            │ │
│ │  ├─ hashed_password (VARCHAR) ← bcrypt hash                    │ │
│ │  ├─ username (VARCHAR)                                         │ │
│ │  ├─ full_name (VARCHAR)                                        │ │
│ │  ├─ is_active (BOOLEAN) ← Checked at login                     │ │
│ │  ├─ role_id (FK) → roles.id                                    │ │
│ │  ├─ position_id (FK) → positions.id (NOT NULL)                 │ │
│ │  └─ created_at, updated_at (TIMESTAMP)                         │ │
│ │                                                                  │ │
│ │  Role Table                                                     │ │
│ │  ├─ id (PK)                                                    │ │
│ │  ├─ name (UNIQUE) ← "admin", "user", "manager"                 │ │
│ │  ├─ description (TEXT)                                         │ │
│ │  └─ created_at, updated_at (TIMESTAMP)                         │ │
│ │                                                                  │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│                                                                     │
│ ┌────────────────────────────────────────────────────────────────┐ │
│ │              Configuration (app/core/config.py)                │ │
│ │                                                                │ │
│ │  secret_key: str                                               │ │
│ │  ├─ From: os.getenv("SECRET_KEY")                             │ │
│ │  └─ Purpose: Sign JWT tokens                                  │ │
│ │                                                                │ │
│ │  algorithm: str = "HS256"                                      │ │
│ │  ├─ HMAC with SHA-256                                         │ │
│ │  └─ Used for token signing/verification                       │ │
│ │                                                                │ │
│ │  access_token_expire_minutes: int = 30                         │ │
│ │  └─ Token validity period (default: 30 minutes)               │ │
│ │                                                                │ │
│ │  allowed_origins: list                                         │ │
│ │  └─ CORS: ["http://localhost:5173", "http://localhost:3000"]  │ │
│ │                                                                │ │
│ └────────────────────────────────────────────────────────────────┘ │
│                                                                     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Request/Response Flow Diagram

### Login Flow (POST /auth/login)

```
CLIENT REQUEST:
┌────────────────────────────────────────┐
│ POST /auth/login                       │
│ Content-Type: application/json         │
│                                        │
│ {                                      │
│   "email": "user@example.com",         │
│   "password": "securepassword123"      │
│ }                                      │
└────────┬─────────────────────────────────┘
         │
         ↓
VALIDATION (Schema):
┌────────────────────────────────────────┐
│ LoginRequest Pydantic model            │
│ ├─ email: EmailStr (validates format)  │
│ ├─ password: str (min 6 chars)         │
│ └─ ✓ Valid → Continue                  │
│   ✗ Invalid → HTTP 422                 │
└────────┬─────────────────────────────────┘
         │
         ↓
AUTHENTICATION (Service):
┌────────────────────────────────────────┐
│ AuthService.authenticate_user()        │
│ ├─ Query User by email                 │
│ ├─ Verify password                     │
│ ├─ Check is_active                     │
│ └─ ✓ Valid → Return user               │
│   ✗ Invalid → Return None              │
└────────┬─────────────────────────────────┘
         │
         ├─ If None → HTTP 401
         │
         ↓ If Valid User
FETCH ROLE (Database):
┌────────────────────────────────────────┐
│ Query Role by user.role_id             │
│ → Get role.name                        │
└────────┬─────────────────────────────────┘
         │
         ↓
TOKEN CREATION (Security):
┌────────────────────────────────────────┐
│ create_access_token({                  │
│   "user_id": 1,                        │
│   "email": "user@example.com",         │
│   "role_id": 2,                        │
│   "role_name": "user",                 │
│   "exp": <timestamp + 30 min>          │
│ })                                     │
│ → jwt.encode(claims, SECRET_KEY)       │
│ → Returns: eyJhbGci...                 │
└────────┬─────────────────────────────────┘
         │
         ↓
API RESPONSE:
┌────────────────────────────────────────┐
│ HTTP 200 OK                            │
│ Content-Type: application/json         │
│                                        │
│ {                                      │
│   "access_token": "eyJhbGci...",       │
│   "token_type": "bearer",              │
│   "user": {                            │
│     "id": 1,                           │
│     "email": "user@example.com",       │
│     "username": "john.doe",            │
│     "full_name": "John Doe",           │
│     "role_id": 2,                      │
│     "role_name": "user"                │
│   }                                    │
│ }                                      │
└────────────────────────────────────────┘
         │
         ↓
CLIENT STORES TOKEN:
┌────────────────────────────────────────┐
│ localStorage.setItem(                  │
│   "access_token",                      │
│   "eyJhbGci..."                        │
│ )                                      │
└────────────────────────────────────────┘
```

### Protected Endpoint Flow (GET /auth/me)

```
CLIENT REQUEST:
┌────────────────────────────────────────┐
│ GET /auth/me                           │
│ Authorization: Bearer eyJhbGci...      │
│                                        │
│ (Token retrieved from localStorage)    │
└────────┬─────────────────────────────────┘
         │
         ↓
EXTRACT TOKEN:
┌────────────────────────────────────────┐
│ HTTPBearer() validates header format   │
│ ├─ Check: "Authorization" header      │
│ ├─ Check: "Bearer <token>" format      │
│ └─ Extract: token = credentials.creds │
└────────┬─────────────────────────────────┘
         │
         ↓
TOKEN VALIDATION:
┌────────────────────────────────────────┐
│ verify_token(token)                    │
│ ├─ jwt.decode(token, SECRET_KEY)       │
│ ├─ Verify signature                    │
│ ├─ Check expiration                    │
│ └─ Return: {user_id, email, ...}       │
│   ✗ Invalid → Return None              │
└────────┬─────────────────────────────────┘
         │
         ├─ If None → HTTP 401
         │
         ↓ If Valid
INJECT CURRENT USER:
┌────────────────────────────────────────┐
│ get_current_user(credentials)          │
│ → returns {                            │
│     "user_id": 1,                      │
│     "email": "user@example.com",       │
│     "role_id": 2,                      │
│     "role_name": "user"                │
│   }                                    │
└────────┬─────────────────────────────────┘
         │
         ↓
FETCH FROM DATABASE:
┌────────────────────────────────────────┐
│ SELECT * FROM users WHERE id = 1       │
│ SELECT * FROM roles WHERE id = 2       │
│                                        │
│ → User found and is_active = True      │
│ → Role found and name = "user"         │
└────────┬─────────────────────────────────┘
         │
         ↓
API RESPONSE:
┌────────────────────────────────────────┐
│ HTTP 200 OK                            │
│ Content-Type: application/json         │
│                                        │
│ {                                      │
│   "id": 1,                             │
│   "email": "user@example.com",         │
│   "username": "john.doe",              │
│   "full_name": "John Doe",             │
│   "is_active": true,                   │
│   "role_id": 2,                        │
│   "role_name": "user",                 │
│   "position_id": 5                     │
│ }                                      │
└────────────────────────────────────────┘
```

---

## Data Flow: Password Hashing

```
New User Registration or Password Change
│
├─ Input: "MySecurePassword123"
│
├─ hash_password(password)
│  └─ pwd_context.hash("MySecurePassword123")
│
├─ Bcrypt Process:
│  ├─ Generate random salt
│  ├─ Combine password + salt
│  ├─ Run through KDF 2^12 times
│  └─ Result: $2b$12$N9qo8uLO...
│
├─ Store in Database:
│  └─ INSERT users (email, hashed_password) 
│      VALUES ('user@ex.com', '$2b$12$N9qo8uLO...')
│
└─ plaintext password never stored ✓

---

User Login
│
├─ Input: "MySecurePassword123"
│
├─ Fetch from DB: hashed_password = "$2b$12$N9qo8uLO..."
│
├─ verify_password(input, hashed)
│  └─ pwd_context.verify(input, hashed)
│
├─ Bcrypt Process:
│  ├─ Extract salt from hash
│  ├─ Run input through same KDF 2^12 times
│  ├─ Compare with stored hash
│  └─ Constant-time comparison (prevent timing attack)
│
├─ Result:
│  ├─ Match → Return True, proceed to token
│  └─ No match → Return False, reject login
│
└─ Input password never compared as plaintext ✓
```

---

## JWT Token Structure

```
Token Format: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX...

├─ Header (Base64URL encoded):
│  {
│    "alg": "HS256",
│    "typ": "JWT"
│  }
│
├─ Payload (Base64URL encoded):
│  {
│    "user_id": 1,
│    "email": "user@example.com",
│    "role_id": 2,
│    "role_name": "user",
│    "exp": 1710768900,      ← Expiration timestamp
│    "iat": 1710765300       ← Issued at timestamp
│  }
│
├─ Signature (HMAC-SHA256):
│  HMACSHA256(
│    base64url(header) + "." + base64url(payload),
│    SECRET_KEY
│  )
│
└─ Format: header.payload.signature
   └─ Each part separated by dot (.)
```

---

## Security Layers

```
┌──────────────────────────────────────────────────┐
│  LAYER 1: NETWORK SECURITY                       │
│  ├─ HTTPS (TLS/SSL) - in production             │
│  ├─ CORS - restrict origins                     │
│  └─ Rate limiting - prevent brute force         │
└──────────────────────────────────────────────────┘
                       ↓
┌──────────────────────────────────────────────────┐
│  LAYER 2: INPUT VALIDATION                       │
│  ├─ Email format validation (EmailStr)          │
│  ├─ Password minimum length (6 chars)           │
│  ├─ Pydantic schema validation                  │
│  └─ Type checking                               │
└──────────────────────────────────────────────────┘
                       ↓
┌──────────────────────────────────────────────────┐
│  LAYER 3: AUTHENTICATION                         │
│  ├─ Password hashing (bcrypt)                   │
│  ├─ Constant-time verification                  │
│  ├─ User active status check                    │
│  └─ JWT token generation                        │
└──────────────────────────────────────────────────┘
                       ↓
┌──────────────────────────────────────────────────┐
│  LAYER 4: TOKEN SECURITY                         │
│  ├─ JWT signature validation (HMAC-SHA256)      │
│  ├─ Token expiration verification               │
│  ├─ Stateless validation (no DB lookup)         │
│  └─ Secret key protection                       │
└──────────────────────────────────────────────────┘
                       ↓
┌──────────────────────────────────────────────────┐
│  LAYER 5: AUTHORIZATION                          │
│  ├─ Role-based access control (RBAC)            │
│  ├─ Admin-only endpoint protection              │
│  ├─ Resource-level permissions                  │
│  └─ Custom role validation                      │
└──────────────────────────────────────────────────┘
                       ↓
┌──────────────────────────────────────────────────┐
│  LAYER 6: ERROR HANDLING                         │
│  ├─ Non-specific error messages                 │
│  ├─ No password information in responses        │
│  ├─ Proper HTTP status codes                    │
│  └─ Logging for monitoring                      │
└──────────────────────────────────────────────────┘
```

---

## Code Module Dependencies

```
main.py
├─ depends on: auth_router
│  ├─ depends on: schemas/auth (Pydantic)
│  ├─ depends on: core/security (get_current_user, create_access_token)
│  ├─ depends on: services/auth_service (authenticate_user)
│  ├─ depends on: db/session (get_db)
│  └─ depends on: models/user (User, Role)
│
auth_router.py
├─ depends on: schemas/auth (LoginRequest, TokenResponse, CurrentUserResponse)
├─ depends on: core/security (get_current_user, create_access_token)
├─ depends on: services/auth_service (authenticate_user, create_token_data)
├─ depends on: models/user (User, Role)
└─ depends on: db/session (get_db)

auth_service.py
├─ depends on: core/security (hash_password, verify_password)
├─ depends on: models/user (User, Role)
├─ depends on: schemas/auth (TokenData, UserLoginResponse)
└─ depends on: sqlalchemy.orm (Session)

security.py
├─ depends on: core/config (settings)
├─ depends on: passlib (CryptContext)
├─ depends on: python-jose (jwt)
└─ depends on: fastapi (Depends, HTTPException, HTTPBearer)

config.py
├─ pydantic (BaseSettings)
└─ python-dotenv (load_dotenv)
```

---

**Complete Authentication System Architecture**
**Generated:** March 17, 2024
**Status:** Production-Ready ✅
