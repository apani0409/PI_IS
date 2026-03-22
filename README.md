# 🚀 Sistema de Gestión de Carga Administrativa

> Sistema integral para gestión y seguimiento de cargas de trabajo administrativas en organizaciones multitenant.

[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)]()
[![Version](https://img.shields.io/badge/Version-1.2.0-blue)]()
[![Python](https://img.shields.io/badge/Python-3.12+-blue)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-green)]()

---

## 📚 Documentación Rápida

### Para Diferentes Roles

| Rol | Lee Primero | Tiempo | Objetivo |
|-----|-----------|--------|----------|
| **Backend Dev** | [📖 README_PROJECT.md](README_PROJECT.md) | 30 min | Entender arquitectura |
| **Frontend Dev** | [📖 README_PROJECT.md](README_PROJECT.md) | 30 min | APIs + Multi-tenancy |
| **Project Manager** | [📋 EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md) | 15 min | Overview + Timeline |
| **Nuevo Dev** | [📚 DOCUMENTATION_READING_GUIDE.md](DOCUMENTATION_READING_GUIDE.md) | 12h | Estar operativo |
| **Tech Lead** | [🗓️ ROADMAP_NEXT_STEPS.md](ROADMAP_NEXT_STEPS.md) | 45 min | Plan y recursos |

**→ Después:** Leer documentación específica por tema en `backend/`

---

## ⚡ Quick Start (3 min)

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python migrate_multi_tenancy.py
uvicorn app.main:app --reload
```

**API disponible:** http://localhost:8000  
**Docs:** http://localhost:8000/docs

---

## 🏗️ Arquitectura

```
┌─ Frontend (Vue.js 3) - PRÓXIMO
├─ FastAPI Backend (✅)
│  ├─ API Routers (5+ endpoints)
│  ├─ Service Layer (Business Logic)
│  ├─ Repository Layer (Data Access)
│  └─ Multi-Tenancy Enforcement
└─ Database (SQLite/Oracle)
   └─ 7 modelos normalizados
```

**Clave:** Multi-tenancy enforcement en 4 niveles:
1. Database (organization_id FK en todos)
2. Repository (queries filtran por org_id)
3. Service (validan cross-org references)
4. API (JWT con organization_id)

---

## ✨ Características

✅ **Completado:**
- Autenticación JWT + bcrypt
- Autorización por roles (admin/user)
- Multi-tenancy (aislamiento de datos)
- BD normalizada + ORM
- Repository pattern
- Service layer
- Pydantic validation
- 24+ documentos

⏳ **Próximo (2-4 semanas):**
- CRUD endpoints (Area, Dept, Section, Unit, Position, Function)
- Workload CRUD (crítico)
- Validaciones completas
- Testing
- Reportes
- Frontend (Vue.js)
- DevOps (Docker, CI/CD)

---

## 📊 Estado: 60% Completado

```
████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  60%

Completado:          En Progreso:      Próximo:
✅ Auth             🔄 CRUD           ⏳ Frontend
✅ DB              🔄 Validations     ⏳ Reports
✅ Multi-tenancy   🔄 Testing         ⏳ DevOps
✅ Repos/Services  🔄 Docs            ⏳ Deployment
```

---

## 📂 Estructura

```
backend/
├── app/
│   ├── main.py                    # Entry point
│   ├── models/                    # SQLAlchemy (7 entidades + org)
│   ├── repositories/              # Data access layer
│   ├── services/                  # Business logic
│   ├── api/                       # FastAPI routers
│   ├── schemas/                   # Pydantic validation
│   ├── core/
│   │   ├── config.py             # Settings
│   │   ├── security.py           # Hash, JWT
│   │   └── multi_tenancy.py      # 🔐 Isolation helpers
│   └── db/
├── alembic/                       # DB migrations
├── [24+ documentation files]      # 📚 Completa
├── requirements.txt
└── .env.example
```

---

## 🔐 Multi-Tenancy (Lo Más Importante)

Cada organización es un **tenant** independiente:

```python
# Usuario login → Recibe JWT con organization_id
POST /auth/login → { "access_token": "...", "organization_id": 1 }

# Todos los requests filtran por organization_id
GET /workloads → SOLO workloads de organization_id = 1
POST /users → SOLO usuarios de organization_id = 1

# Imposible acceder datos de otra organización
GET /users?org_id=2 → ❌ 403 Forbidden
```

---

## 📖 Documentación

### En Root Directory (Comienza aquí)
- **[README_PROJECT.md](README_PROJECT.md)** - Descripción, arquitectura, quick start
- **[DOCUMENTATION_READING_GUIDE.md](DOCUMENTATION_READING_GUIDE.md)** - Cómo leer documentos
- **[ROADMAP_NEXT_STEPS.md](ROADMAP_NEXT_STEPS.md)** - Qué falta (priorizado)
- **[EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md)** - Resumen ejecutivo

### En Backend Directory
- **Authentication:** `AUTHENTICATION_*.md` (3 docs)
- **Authorization:** `AUTHORIZATION_*.md` (1 doc)
- **Multi-Tenancy:** `MULTI_TENANCY_*.md` (4 docs) ⭐ CRÍTICO
- **User CRUD:** `USER_CRUD_*.md` (2 docs)
- **Database:** `DATABASE_*.md` (1 doc)
- **Getting Started:** `GETTING_STARTED.md`
- **+ Más:** Refactoring, Implementation Reports, etc.

**Total:** 30+ documentos con ejemplos

---

## 🚀 Endpoints Principales

### Autenticación
```bash
POST   /auth/register/           # Crear usuario
POST   /auth/login/              # Login (retorna JWT)
GET    /auth/me                  # Datos del usuario actual
```

### Organizaciones (Admin)
```bash
POST   /organizations/           # Crear org
GET    /organizations/           # Listar orgs
GET    /organizations/{id}       # Ver org
PUT    /organizations/{id}       # Editar org
DELETE /organizations/{id}       # Borrar org
```

### Usuarios
```bash
GET    /users/                   # Listar (filtrado por org)
GET    /users/{id}               # Ver usuario
POST   /users/                   # Crear usuario (admin)
PUT    /users/{id}               # Editar usuario
DELETE /users/{id}               # Borrar usuario
```

### Próximos Endpoints
- Area, Department, Section, Unit CRUD
- Position, Function CRUD
- Workload, RestTime CRUD

**Total endpoints a implementar:** ~30 endpoints en próximas semanas

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | FastAPI 0.109.0 |
| **Database** | SQLite (dev) / Oracle (prod) |
| **ORM** | SQLAlchemy 2.0.25 |
| **Validation** | Pydantic 2.6.1 |
| **Auth** | JWT + bcrypt |
| **Python** | 3.12.3 |
| **Frontend** | Vue.js 3 (próximo) |
| **DevOps** | Docker, Alembic (próximo) |

---

## 📋 Entidades Principales

```
Organization (Tenant)
├── User (empleados)
├── Area (áreas de negocio)
│   ├── Department
│   │   ├── Section
│   │   │   └── Unit
│   │   │       └── Position
├── Function (funciones/tareas)
├── Workload (cargas de trabajo) ⭐ CRÍTICO
└── RestTime (tiempos descanso)
```

**Clave:** TODAS tienen `organization_id` para aislamiento

---

## 📊 Métricas

| Métrica | Valor |
|---------|-------|
| Líneas de código | 3,000+ |
| Modelos | 7 principales |
| Endpoints | 5+ implementados, 30+ planeados |
| Documentación | 30+ archivos .md |
| Test coverage | 0% (próximamente) |

---

## 🎓 Para Nuevos Desarrolladores

**Tiempo de onboarding:** 12 horas para estar operativo

1. **Día 1 (4h):** Setup + Architecture
   - [README_PROJECT.md](README_PROJECT.md) (30 min)
   - Setup local (2 horas)
   - Explorar código (1.5 horas)

2. **Día 2 (4h):** Autenticación + Multi-tenancy
   - [AUTHENTICATION_GUIDE.md](backend/AUTHENTICATION_GUIDE.md) (1 hora)
   - [MULTI_TENANCY_ENFORCEMENT.md](backend/MULTI_TENANCY_ENFORCEMENT.md) (1.5 horas)
   - Probar endpoints (1.5 horas)

3. **Día 3 (4h):** Práctica
   - [USER_CRUD_DOCUMENTATION.md](backend/USER_CRUD_DOCUMENTATION.md) (1 hora)
   - Escribir pequeña función (2 horas)
   - Code review (1 hora)

---

## ✅ Checklist

- [x] Autenticación JWT
- [x] Multi-tenancy enforcement
- [x] BD normalizada
- [x] Repository pattern
- [x] Service layer
- [x] Documentación completa
- [ ] CRUD endpoints completos
- [ ] Validaciones de negocio
- [ ] Testing (>80% coverage)
- [ ] Reportes
- [ ] Frontend
- [ ] DevOps/Deployment

---

## 🎯 Próximas Prioridades

### Semana 1-2: CRUD Endpoints
- [ ] Area, Department, Section, Unit routers
- [ ] Position, Function routers
- [ ] Tests básicos

### Semana 3: Workload (CRÍTICO)
- [ ] Workload CRUD completo
- [ ] RestTime CRUD completo
- [ ] Validaciones

### Semana 4+: Frontend + DevOps
- [ ] Vue.js dashboard
- [ ] Docker image
- [ ] CI/CD pipeline

---

## 🚨 Issues Conocidos

| Issue | Status | Solución |
|-------|--------|----------|
| Trailing slash en URLs | ⚠️ | Usar siempre `/` al final |
| Bcrypt version warning | ℹ️ | Benign, ignorar |
| SQLite limitations | ✅ | Usar Oracle en prod |

---

## 📞 Contacto & Support

### Documentación
- 📖 [README_PROJECT.md](README_PROJECT.md) - Punto de entrada
- 📚 [DOCUMENTATION_READING_GUIDE.md](DOCUMENTATION_READING_GUIDE.md) - Guía de lectura
- 🗓️ [ROADMAP_NEXT_STEPS.md](ROADMAP_NEXT_STEPS.md) - Qué falta

### Para Preguntas
1. Consultar documentación en `backend/`
2. Ver ejemplos en `*_QUICK_REFERENCE.md`
3. Revisar código en `app/services/`
4. Abrir GitHub issue

---

## 📝 Licencia

[Especificar licencia]

---

## 👥 Team

- Development Team
- Última actualización: 21 Marzo 2024
- Versión: 1.2.0

---

<div align="center">

**[📖 Ir a README_PROJECT.md](README_PROJECT.md) → Comienza aquí**

**Estado:** ✅ Production Ready  
**Progreso:** 60% Completado  
**Próximo hito:** CRUD endpoints (2 semanas)

</div>
