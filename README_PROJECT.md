# Sistema de Gestión de Carga Administrativa (Administrative Workload Management System)

## 📋 Descripción del Proyecto

Sistema web integral para la gestión y seguimiento de cargas de trabajo administrativas en organizaciones. Permite a los usuarios registrar, monitorear y reportar sus horas de trabajo distribuidas entre diferentes funciones, incluyendo horas normales, extras y tiempos de descanso.

**Características Principales:**
- ✅ Multi-tenancy: Soporte para múltiples organizaciones independientes
- ✅ Autenticación JWT: Sistema seguro de tokens
- ✅ Control de Roles: Admin y usuarios regulares
- ✅ CRUD completo para entidades del sistema
- ✅ Gestión de cargas de trabajo (Workloads)
- ✅ Seguimiento de tiempos de descanso
- ✅ Arquitectura en capas (Repository → Service → Router)
- ✅ Validación con Pydantic
- ✅ Base de datos normalizada (SQLAlchemy ORM)

---

## 🏗️ Arquitectura del Sistema

### Stack Tecnológico

```
Frontend: Vue.js 3 (próximo a implementar)
Backend: FastAPI 0.109.0
Base de Datos: SQLite (desarrollo) | Oracle (producción)
ORM: SQLAlchemy 2.0.25
Validación: Pydantic 2.6.1
Autenticación: JWT con bcrypt
```

### Arquitectura en Capas

```
┌─────────────────────────────────────────┐
│         API Layer (Routers)             │
│    FastAPI endpoints con validación     │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│      Service Layer (Business Logic)     │
│    Lógica de negocio e validaciones     │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│    Repository Layer (Data Access)       │
│    Queries y operaciones de BD          │
└──────────────┬──────────────────────────┘
               │
┌──────────────┴──────────────────────────┐
│      SQLAlchemy ORM + SQLite/Oracle     │
│         Base de Datos                   │
└─────────────────────────────────────────┘
```

### Modelo de Datos - Multi-Tenancy

```
Organization (Raíz)
├── User (muchos usuarios por org)
│   ├── Position (puesto del usuario)
│   ├── Workload (cargas de trabajo)
│   └── RestTime (tiempos de descanso)
├── Area (áreas dentro de la org)
│   ├── Department (departamentos)
│   │   ├── Section (secciones)
│   │   │   └── Unit (unidades)
│   │   │       └── Position (puestos)
├── Function (funciones específicas de org)
│   └── Position (relación many-to-many)
└── WorkloadStatus (estados de carga)
```

**Clave: Todo está ligado a `organization_id` para aislamiento de datos**

---

## 📚 Guía de Lectura de Documentación

### Para Nuevos Desarrolladores (Orden recomendado)

#### 1. **Introducción** (30 min)
   - [ ] **README.md** (este archivo)
   - [ ] **GETTING_STARTED.md** - Configuración inicial del proyecto

#### 2. **Autenticación** (1-2 horas)
   - [ ] **AUTHENTICATION_GUIDE.md** - Conceptos de autenticación
   - [ ] **AUTHENTICATION_ARCHITECTURE.md** - Diseño técnico
   - [ ] **AUTHENTICATION_QUICK_REFERENCE.md** - Referencia rápida

#### 3. **Autorización** (45 min)
   - [ ] **AUTHORIZATION_ENFORCEMENT.md** - Cómo funciona la autorización

#### 4. **Multi-Tenancy** (2-3 horas) ⭐ CRÍTICO
   - [ ] **MULTI_TENANCY_ENFORCEMENT.md** - Conceptos fundamentales
   - [ ] **MULTI_TENANCY_IMPLEMENTATION_SUMMARY.md** - Detalles técnicos
   - [ ] **MULTI_TENANCY_QUICK_REFERENCE.md** - Referencia rápida

#### 5. **CRUD de Usuarios** (1 hora)
   - [ ] **USER_CRUD_DOCUMENTATION.md** - Gestión de usuarios
   - [ ] **USER_CRUD_QUICK_REFERENCE.md** - Ejemplos rápidos

#### 6. **Estructura de BD** (1 hora)
   - [ ] **DATABASE_NORMALIZATION_REVIEW.md** - Normalización y esquema

#### 7. **Mejoras y Refactoring** (opcional, para contexto histórico)
   - [ ] **REFACTORING_SUMMARY.md** - Resumen de mejoras
   - [ ] **IMPROVEMENT_PLAN.md** - Plan futuro

---

## 🚀 Quick Start

### 1. Instalación

```bash
# Clonar repositorio
git clone <repo-url>
cd PI_IS/backend

# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Configuración

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con valores locales
# Asegurarse de tener:
# DEBUG=true
# DATABASE_URL=sqlite:///./workload_management.db
# SECRET_KEY=your-secret-key-change-in-production
```

### 3. Base de Datos

```bash
# Ejecutar migraciones
alembic upgrade head

# Ejecutar migración de multi-tenancy
python migrate_multi_tenancy.py
```

### 4. Iniciar Servidor

```bash
# Desarrollo (con auto-reload)
uvicorn app.main:app --reload

# Producción
python -m app.main
```

**API disponible en:** `http://localhost:8000`
**Documentación:** `http://localhost:8000/docs` (Swagger UI)

---

## 📁 Estructura del Proyecto

```
backend/
├── alembic/                      # Migraciones de base de datos
│   ├── versions/                 # Scripts de migración
│   └── env.py
├── app/
│   ├── main.py                   # Punto de entrada de la aplicación
│   ├── core/
│   │   ├── config.py             # Configuración global
│   │   ├── security.py           # Funciones de seguridad (hash, JWT)
│   │   └── multi_tenancy.py      # Utilidades de aislamiento multi-tenant
│   ├── db/
│   │   ├── base.py               # Base SQLAlchemy
│   │   ├── session.py            # Gestión de sesiones
│   │   └── dependencies.py       # Dependencias compartidas
│   ├── models/                   # Modelos SQLAlchemy ORM
│   │   ├── __init__.py
│   │   ├── organization.py       # Organization, Area, Department, Section, Unit
│   │   ├── user.py               # User, Role
│   │   ├── position.py           # Position, PositionType
│   │   ├── function.py           # Function (ahora con organization_id)
│   │   ├── workload.py           # Workload, RestTime
│   │   ├── workload_status.py    # WorkloadStatus
│   │   └── function_reference.py # FunctionType, Frequency, etc.
│   ├── schemas/                  # Esquemas Pydantic para validación
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── organization.py
│   │   └── ...
│   ├── repositories/             # Data Access Layer (DAL)
│   │   ├── __init__.py
│   │   ├── user_repository.py    # CRUD User (con org filtering)
│   │   ├── organization_repository.py
│   │   ├── organization_structure_repository.py  # Area, Dept, Section, Unit
│   │   └── entity_repository.py  # Position, Function, Workload
│   ├── services/                 # Business Logic Layer (BLL)
│   │   ├── __init__.py
│   │   ├── auth_service.py       # Autenticación
│   │   ├── user_service.py       # Lógica de usuarios (con org context)
│   │   └── ...
│   └── api/                      # API Routers
│       ├── __init__.py
│       ├── auth_router.py        # POST /auth/register, /auth/login, /auth/me
│       ├── user_router.py        # CRUD de usuarios
│       ├── organization_router.py # CRUD de organizaciones
│       └── ...
├── migrate_organizations.py      # Script para migración inicial de org
├── migrate_multi_tenancy.py      # Script para agregar org_id a todas tablas
├── requirements.txt              # Dependencias Python
├── .env.example                  # Plantilla de variables de entorno
└── README.md                     # Documentación (este archivo)
```

---

## 🔐 Multi-Tenancy: Lo más Importante

### ¿Qué es Multi-Tenancy?

Cada **Organization** es un "inquilino" (tenant) independiente. Los usuarios de una organización **SOLO** pueden ver datos de su propia organización.

### Cómo se Enforce (Aplicación)

#### 1. **Nivel Base de Datos** ✅
- Cada tabla relevante tiene columna `organization_id` (FK a `organizations.id`)
- Constraints únicos incluyen `organization_id`: `UNIQUE(organization_id, name)`

#### 2. **Nivel Repository** ✅
```python
# Siempre filtrar por organization_id
def get_all(db: Session, organization_id: int):
    return db.query(User).filter(
        User.organization_id == organization_id
    ).all()
```

#### 3. **Nivel Service** ✅
```python
# Service recibe organization_id del usuario autenticado
def get_user(db, user_id, organization_id):
    # Validar que user_id pertenece a organization_id
    user = UserRepository.get_by_id(db, user_id, organization_id)
    if not user:
        raise MultiTenancyError(...)
```

#### 4. **Nivel API** ✅
```python
# JWT token incluye organization_id
@router.get("/users/{id}")
def get_user(id: int, current_user = Depends(get_current_user)):
    # current_user.organization_id validado por JWT
    service.get_user(db, id, current_user.organization_id)
```

### Flujo de Aislamiento de Datos

```
1. Usuario hace login → Recibe JWT con organization_id
2. Usuario hace request → JWT extraído y validado
3. Endpoint obtiene current_user.organization_id
4. Service valida user_id pertenece a esa org
5. Repository filtra todos queries por organization_id
6. BD retorna SOLO datos de esa organización
```

---

## 🔄 Flujos Principales

### 1. Registro de Usuario

```
POST /auth/register
{
  "email": "usuario@empresa.com",
  "username": "usuario",
  "password": "secure_pass",
  "full_name": "Juan Pérez"
}
↓
1. Validar email único
2. Hash password
3. Crear User (asignar a default org)
4. Retornar JWT token
```

### 2. Login

```
POST /auth/login
{
  "username": "usuario",
  "password": "secure_pass"
}
↓
1. Buscar usuario
2. Validar password
3. Crear JWT (incluir organization_id)
4. Retornar token
```

### 3. Crear Carga de Trabajo

```
POST /workloads/
{
  "user_id": 1,
  "function_id": 5,
  "week_date": "2024-03-18",
  "normal_hours": 40,
  "extra_hours": 5
}
↓
1. Validar user_id pertenece a current_user.organization_id
2. Validar function_id pertenece a esa org
3. Crear Workload con organization_id
4. Retornar 201 Created
```

---

## 📊 Entidades Principales

### Organization (Tenant)
- ID único por sistema
- Name, Code (únicos)
- Email, Phone, Address
- Contiene: Users, Areas, Functions, Workloads

### User
- Email, Username (únicos globales)
- Password (hasheado)
- organization_id (requieren en todas operaciones)
- role_id (admin/user)
- position_id (opcional)

### Position
- unit_id (FK)
- organization_id (FK) ← **Multi-tenancy**
- name
- position_type_id

### Function
- organization_id (FK) ← **Multi-tenancy**
- name (único por org)
- function_type_id
- frequency_id

### Workload
- organization_id (FK) ← **Multi-tenancy**
- user_id (FK)
- function_id (FK)
- week_date
- normal_hours, extra_hours
- status_id

### RestTime
- organization_id (FK) ← **Multi-tenancy**
- user_id (FK)
- week_date
- coffee_hours, lunch_hours, permission_hours

---

## 🛠️ Desarrollo

### Crear Nueva Entidad

```
1. Crear Modelo en app/models/
   - Agregar organization_id FK
   - Agregar UniqueConstraint con organization_id

2. Crear Repository en app/repositories/
   - Todos los get_* métodos filtran por organization_id
   - create() valida parent entities están en misma org

3. Crear Service en app/services/
   - Reciben organization_id como parámetro
   - Validan references con validate_cross_org_references()

4. Crear Schemas en app/schemas/
   - Request: campos para creación
   - Response: incluir organization_id

5. Crear Router en app/api/
   - Extraer organization_id de current_user
   - Pasar a service

6. Crear Migration
   - alembic revision --autogenerate -m "Add new entity"
```

### Validación de Multi-Tenancy

```python
from app.core.multi_tenancy import (
    validate_cross_org_references,
    MultiTenancyError
)

# En service:
parent = get_parent(db, parent_id, org_id)
child = get_child(db, child_id, org_id)

# Validar que no mezclar orgs
validate_cross_org_references(
    db,
    parent.organization_id,
    child,
    "child entity"
)
```

---

## 🧪 Testing

### Ejemplos con cURL

#### Registrarse
```bash
curl -X POST http://localhost:8000/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123",
    "full_name": "Test User"
  }'
```

#### Login
```bash
curl -X POST http://localhost:8000/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }'
```

#### Obtener Datos de Usuario (requiere token)
```bash
TOKEN="eyJ0eXAiOiJKV1QiLCJhbGc..."

curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🚨 Issues Conocidos

### 1. Trailing Slash en Endpoints
- FastAPI redirige `/users` → `/users/`
- **Solución:** Usar siempre URLs con `/`

### 2. Bcrypt Version Warning
- Aviso en logs pero funciona correctamente
- **Solución:** Benign, ignorar

### 3. SQLite Limitations (Desarrollo)
- No soporta ALTER TABLE para constraints
- **Solución:** Usar Oracle en producción

---

## ✅ Checklist de Implementación

### Completado ✅
- [x] Autenticación JWT
- [x] Autorización basada en roles
- [x] Modelos de BD con multi-tenancy
- [x] Repositories con filtering por org
- [x] Services con validación de org
- [x] Routers con protección
- [x] Pydantic schemas
- [x] Migraciones de BD
- [x] Documentación de multi-tenancy

### Próximas Fases 🔄

#### **Fase 1: Enforcement Estricto** (1-2 semanas)
- [ ] Agregar super-admin role (acceso cross-org)
- [ ] Verificaciones cruzadas en todos endpoints
- [ ] Rate limiting por organización
- [ ] Audit logging de accesos

#### **Fase 2: CRUD Completo** (2-3 semanas)
- [ ] Endpoints para Area, Department, Section, Unit
- [ ] Endpoints para Position con validación org
- [ ] Endpoints para Function por organización
- [ ] Endpoints para Workload (crear, listar, actualizar)
- [ ] Endpoints para RestTime

#### **Fase 3: Reportes y Analytics** (2-3 semanas)
- [ ] Reportes de carga por función
- [ ] Gráficos de horas extra
- [ ] Exportar a Excel
- [ ] Estadísticas por departamento

#### **Fase 4: Frontend** (3-4 semanas)
- [ ] Dashboard en Vue.js
- [ ] Formularios de login/registro
- [ ] CRUD interfaces
- [ ] Gráficos interactivos
- [ ] Responsive design

#### **Fase 5: Deployment** (1 semana)
- [ ] Integración con Oracle
- [ ] SSL/HTTPS
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Backup y disaster recovery

---

## 📞 Contacto y Soporte

**Para preguntas:**
- Revisar documentación en orden (arriba)
- Consultar QUICK_REFERENCE files para ejemplos
- Revisar código en `app/services/` para lógica
- Revisar tests para casos de uso

**Documentos Clave:**
- Multi-Tenancy: `MULTI_TENANCY_ENFORCEMENT.md`
- Autenticación: `AUTHENTICATION_ARCHITECTURE.md`
- CRUD: `USER_CRUD_DOCUMENTATION.md`

---

## 📝 License

[Especificar licencia del proyecto]

---

## 🎯 Versión Actual

**v1.2.0** - Multi-Tenancy Implementation Complete

**Última actualización:** Marzo 2024
**Estado:** Production Ready (con Phase 1 recomendado antes de deploy)

---

**Created by:** Development Team
**Última modificación:** 2024-03-21
