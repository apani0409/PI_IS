# FastAPI Backend - Quick Start Guide

## ✅ Server is Running!

The FastAPI backend server is currently running on `http://127.0.0.1:8000`

### Health Check
```bash
curl http://127.0.0.1:8000/health
```

Response:
```json
{
    "status": "healthy",
    "app": "Administrative Workload Management System",
    "version": "1.0.0",
    "database": "sqlite"
}
```

---

## 🚀 Starting the Server

### Using Virtual Environment (Recommended)

```bash
cd /home/sandro/Dev/UCR/PI_IS/backend

# Start server
./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000

# With auto-reload (development):
./venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Or Use the Full Path

```bash
/home/sandro/Dev/UCR/PI_IS/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

---

## 📚 Available Endpoints

### Health Check
- **GET** `/health`
- **GET** `/` (root)

### Authentication (Phase 5 - Ready)
- **POST** `/auth/login` - User login
- **GET** `/auth/me` - Get current user

### API Documentation
- **GET** `/docs` - Interactive API docs (Swagger UI)
- **GET** `/redoc` - Alternative API docs (ReDoc)

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Application
APP_NAME="Administrative Workload Management System"
APP_VERSION="1.0.0"
DEBUG=True

# Database
DATABASE_URL=sqlite:///./test.db
# For production Oracle:
# DATABASE_URL=oracle+oracledb://user:password@host:1521/service_name

# Security
SECRET_KEY=your-256-bit-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

---

## 🧪 Testing the API

### Using curl

#### 1. Check API is Running
```bash
curl http://127.0.0.1:8000/health
```

#### 2. View API Documentation
Visit `http://127.0.0.1:8000/docs` in your browser

#### 3. Create a Test User (when database is set up)
```bash
# First, you need to create a user in the database
# Then test login
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

---

## 📂 Project Structure

```
backend/
├── app/
│   ├── api/              # API endpoints
│   │   └── auth_router.py
│   ├── core/             # Core functionality
│   │   ├── config.py
│   │   └── security.py   # Auth & password hashing
│   ├── db/               # Database
│   │   ├── base.py
│   │   ├── session.py
│   │   └── __init__.py
│   ├── models/           # SQLAlchemy models
│   │   ├── user.py
│   │   ├── organization.py
│   │   ├── position.py
│   │   ├── function.py
│   │   ├── workload.py
│   │   └── __init__.py
│   ├── schemas/          # Pydantic schemas
│   │   └── auth.py
│   ├── services/         # Business logic
│   │   └── auth_service.py
│   ├── main.py           # FastAPI app entry point
│   └── __init__.py
├── venv/                 # Virtual environment
├── requirements.txt      # Dependencies
├── pyproject.toml        # Project config
├── .env                  # Environment variables
└── README.md

```

---

## 🔐 Authentication System (Phase 5)

The authentication system is **fully implemented** and ready to use:

### Components
- ✅ Password hashing (bcrypt)
- ✅ JWT token generation/validation
- ✅ Login endpoint
- ✅ Current user endpoint
- ✅ Role-based access control
- ✅ Admin role protection

### Files
- `app/core/security.py` - Security utilities
- `app/services/auth_service.py` - Auth business logic
- `app/schemas/auth.py` - Request/response schemas
- `app/api/auth_router.py` - API endpoints

### Documentation
See the following files for complete information:
- `AUTHENTICATION_GUIDE.md` - Complete reference
- `AUTHENTICATION_QUICK_REFERENCE.md` - Quick start
- `DOCUMENTATION_INDEX.md` - Navigation guide

---

## 📦 Dependencies

All dependencies are installed in the virtual environment:

```
fastapi==0.109.0
uvicorn[standard]==0.27.0
SQLAlchemy==2.0.25
pydantic==2.6.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.1.2
python-dotenv==1.0.0
email-validator==2.1.0
```

To install: `./venv/bin/pip install -r requirements.txt`

---

## 🐛 Troubleshooting

### Port 8000 Already in Use
```bash
# Find and kill the process
lsof -i :8000
kill -9 <PID>

# Or use a different port
./venv/bin/uvicorn app.main:app --port 8001
```

### ModuleNotFoundError: No module named 'app'
- Make sure you're running the command from the `backend` directory
- Or use the full path to uvicorn: `/home/sandro/Dev/UCR/PI_IS/backend/venv/bin/uvicorn`

### Import Errors
- Make sure virtual environment is activated: `source venv/bin/activate`
- Or use the full path to Python: `/path/to/venv/bin/python`

---

## 📖 Next Steps

1. **View API Docs**: Visit `http://127.0.0.1:8000/docs`
2. **Set Up Database**: Create test users
3. **Test Authentication**: Try login endpoint
4. **Implement CRUD**: Create endpoints for all models
5. **Frontend Integration**: Connect Vue 3 frontend

---

## 🔗 Useful Commands

```bash
# Activate virtual environment
source /home/sandro/Dev/UCR/PI_IS/backend/venv/bin/activate

# Start server
uvicorn app.main:app --host 127.0.0.1 --port 8000

# Start with auto-reload
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# Install packages
pip install package-name

# List installed packages
pip list

# Deactivate virtual environment
deactivate
```

---

**Backend Status:** ✅ Running and Ready
**Date:** March 17, 2026
**Phase:** 5 - Authentication Complete
