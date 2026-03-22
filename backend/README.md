# Backend - Administrative Workload Management System

FastAPI backend for managing and tracking administrative workloads across organizations with multi-tenancy support.

**🎯 Start here:** 
- **New to project?** Read [`../README_PROJECT.md`](../README_PROJECT.md)
- **Need guidance?** Read [`../DOCUMENTATION_READING_GUIDE.md`](../DOCUMENTATION_READING_GUIDE.md)
- **What's next?** Read [`../ROADMAP_NEXT_STEPS.md`](../ROADMAP_NEXT_STEPS.md)
- **Executive summary?** Read [`../EXECUTIVE_SUMMARY.md`](../EXECUTIVE_SUMMARY.md)

## Setup

### 1. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
Create a `.env` file in the backend directory:

#### Development (SQLite)
```env
DEBUG=true
DATABASE_URL=sqlite:///./workload_management.db
DB_DRIVER=sqlite
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
ALLOWED_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
```

#### Production (Oracle)
```env
DEBUG=false
DB_DRIVER=oracle
ORACLE_USER=your_user
ORACLE_PASSWORD=your_password
ORACLE_HOST=your_host
ORACLE_PORT=1521
ORACLE_DATABASE=XEPDB1
SECRET_KEY=your-secure-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
ALLOWED_ORIGINS=["https://yourdomain.com"]
```

### 4. Run database migrations
```bash
alembic upgrade head
```

### 5. Start the application
```bash
python -m app.main
# or
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── core/
│   │   ├── config.py        # Settings and configuration
│   │   └── __init__.py
│   ├── db/
│   │   ├── base.py          # SQLAlchemy base
│   │   ├── session.py       # Database session management
│   │   └── __init__.py
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic validation schemas
│   ├── repositories/        # Data access layer
│   ├── services/            # Business logic layer
│   ├── api/                 # API endpoints/routers
│   └── modules/             # Feature modules
├── alembic/                 # Database migrations
│   ├── env.py
│   ├── script.py.mako
│   ├── versions/
│   └── alembic.ini
├── requirements.txt
└── README.md
```

## Architecture

The backend follows a layered architecture:

1. **API Layer**: FastAPI routers handling HTTP requests
2. **Service Layer**: Business logic and domain operations
3. **Repository Layer**: Data access and database operations
4. **Models**: SQLAlchemy ORM models
5. **Schemas**: Pydantic request/response validation

## Database

The system supports both SQLite (development) and Oracle (production).

### Creating migrations

After defining new models, create a migration:

```bash
alembic revision --autogenerate -m "Add new model"
```

Apply migrations:

```bash
alembic upgrade head
```

## Security

- Passwords are hashed using bcrypt
- JWT tokens for authentication
- CORS configuration for allowed origins
- Pydantic input validation
- SQLAlchemy ORM prevents SQL injection

## Development

### Code formatting
```bash
black .
isort .
```

### Linting
```bash
flake8 .
mypy .
```

### Running tests
```bash
pytest
```
