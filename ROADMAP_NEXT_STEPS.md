# 📋 Roadmap de Implementación - Qué Falta

## Estado General: 60% Completado ✅

**Implementado:**
- ✅ Autenticación (JWT + bcrypt)
- ✅ Autorización (roles)
- ✅ Multi-tenancy (aislamiento de datos)
- ✅ Modelos de BD
- ✅ Repository pattern
- ✅ Service layer
- ✅ Documentación completa

**Faltante:**
- ⏳ Endpoints CRUD restantes
- ⏳ Validaciones de negocio
- ⏳ Frontend
- ⏳ Deployment
- ⏳ Testing completo

---

## 🔴 Prioridad ALTA - Hacer AHORA

### 1. Completar Endpoints CRUD (1-2 semanas)

**Endpoints que falta crear:**

#### Area Management
```
POST /organizations/{org_id}/areas/
GET  /organizations/{org_id}/areas/
GET  /organizations/{org_id}/areas/{area_id}
PUT  /organizations/{org_id}/areas/{area_id}
DELETE /organizations/{org_id}/areas/{area_id}
```

#### Department Management
```
POST /areas/{area_id}/departments/
GET  /areas/{area_id}/departments/
GET  /areas/{area_id}/departments/{dept_id}
PUT  /areas/{area_id}/departments/{dept_id}
DELETE /areas/{area_id}/departments/{dept_id}
```

#### Section Management
```
POST /departments/{dept_id}/sections/
GET  /departments/{dept_id}/sections/
GET  /departments/{dept_id}/sections/{section_id}
PUT  /departments/{dept_id}/sections/{section_id}
DELETE /departments/{dept_id}/sections/{section_id}
```

#### Unit Management
```
POST /sections/{section_id}/units/
GET  /sections/{section_id}/units/
GET  /sections/{section_id}/units/{unit_id}
PUT  /sections/{section_id}/units/{unit_id}
DELETE /sections/{section_id}/units/{unit_id}
```

#### Position Management
```
POST /organizations/{org_id}/positions/
GET  /organizations/{org_id}/positions/
GET  /organizations/{org_id}/positions/{position_id}
PUT  /organizations/{org_id}/positions/{position_id}
DELETE /organizations/{org_id}/positions/{position_id}
```

#### Function Management
```
POST /organizations/{org_id}/functions/
GET  /organizations/{org_id}/functions/
GET  /organizations/{org_id}/functions/{function_id}
PUT  /organizations/{org_id}/functions/{function_id}
DELETE /organizations/{org_id}/functions/{function_id}
```

#### Workload Management (CRÍTICO)
```
POST /organizations/{org_id}/workloads/
GET  /organizations/{org_id}/workloads/
GET  /organizations/{org_id}/users/{user_id}/workloads/
GET  /organizations/{org_id}/workloads/{workload_id}
PUT  /organizations/{org_id}/workloads/{workload_id}
DELETE /organizations/{org_id}/workloads/{workload_id}
GET  /organizations/{org_id}/workloads/week/{week_date}
```

#### RestTime Management
```
POST /organizations/{org_id}/rest-times/
GET  /organizations/{org_id}/users/{user_id}/rest-times/
PUT  /organizations/{org_id}/rest-times/{rest_time_id}
GET  /organizations/{org_id}/rest-times/{rest_time_id}
DELETE /organizations/{org_id}/rest-times/{rest_time_id}
```

**Esfuerzo:** ~3-4 días
**Complejidad:** Media (repetitivo pero necesita validación de org)

---

### 2. Validaciones de Negocio (1 semana)

#### Por Entidad:

**Area:**
- [ ] No permitir duplicar nombre dentro de organización
- [ ] Validar que el área no tenga departamentos antes de borrar

**Department:**
- [ ] Validar que department.area_id pertenece a org del usuario
- [ ] No permitir duplicar nombre por área+org

**Section:**
- [ ] Validar que section.department_id pertenece a org del usuario
- [ ] No permitir duplicar nombre por dept+org

**Unit:**
- [ ] Validar que unit.section_id pertenece a org del usuario
- [ ] No permitir duplicar nombre por section+org

**Position:**
- [ ] Validar que position.unit_id pertenece a org del usuario
- [ ] No permitir asignar usuarios a posiciones de otra org
- [ ] Impedir borrar si hay usuarios asignados

**Function:**
- [ ] Validar que function_type_id, frequency_id existen
- [ ] No permitir duplicar nombre por organización
- [ ] Impedir borrar si hay workloads asociados

**Workload:**
- [ ] Validar que user_id pertenece a la org (CRÍTICO)
- [ ] Validar que function_id pertenece a la org (CRÍTICO)
- [ ] Normal hours + extra hours ≤ 60 horas/semana
- [ ] Validar que semana_date es válida
- [ ] No permitir duplicados (user+function+week)

**RestTime:**
- [ ] Validar que user_id pertenece a org (CRÍTICO)
- [ ] Coffee + lunch + permission ≤ 10 horas
- [ ] No permitir duplicados (user+week)

**Esfuerzo:** ~2-3 días

---

### 3. Testing (Paralelo con 1 y 2)

#### Unit Tests
```
app/tests/
├── test_auth.py
├── test_organizations.py
├── test_areas.py
├── test_departments.py
├── test_positions.py
├── test_functions.py
├── test_workloads.py  ← CRÍTICO
└── test_multi_tenancy.py
```

#### Integration Tests
- [ ] Flujo completo: registro → crear org → crear dept → crear posición
- [ ] Aislamiento: Usuario A no puede ver datos de Usuario B (orgs diferentes)
- [ ] Cross-org validation: No permitir mezclar entidades

**Esfuerzo:** ~2-3 días

---

## 🟡 Prioridad MEDIA - Hacer después

### 4. Reportes (1-2 semanas)

```
GET /organizations/{org_id}/reports/workload/
    ?start_date=2024-01-01&end_date=2024-12-31
    → CSV con totales por función

GET /organizations/{org_id}/reports/extra-hours/
    → Usuarios con más horas extra

GET /organizations/{org_id}/reports/by-department/
    → Carga por departamento

GET /organizations/{org_id}/reports/by-user/
    → Carga por usuario

POST /organizations/{org_id}/reports/export/
    ?format=excel
    → Descargar Excel
```

**Herramientas:** pandas, openpyxl

---

### 5. Enforcement Estricto (1 semana)

```python
# Agregar en TODOS los endpoints:

@router.get("/workloads/")
def list_workloads(
    current_user = Depends(get_current_user),
    org_id: int = Query(...)
):
    # Validar que current_user.organization_id == org_id
    if current_user.organization_id != org_id:
        raise HTTPException(403, "No permission")
    
    # Luego consultar
    return service.get_workloads(db, org_id)
```

**Checklist:**
- [ ] TODOS los endpoints validan org_id del usuario
- [ ] Rate limiting por IP
- [ ] Logging de accesos
- [ ] Audit trail

---

### 6. Admin Panel (2 semanas)

```
GET /admin/organizations/
GET /admin/organizations/{org_id}/users/
GET /admin/organizations/{org_id}/workloads/
POST /admin/organizations/{org_id}/reset-data/
DELETE /admin/organizations/{org_id}/
```

**Features:**
- [ ] Ver todas las orgs
- [ ] Ver usuarios por org
- [ ] Ver cargas por org
- [ ] Resetear datos
- [ ] Borrar org

---

## 🔵 Prioridad BAJA - Después

### 7. Frontend (3-4 semanas)

**Tecnología:** Vue.js 3 (TypeScript recomendado)

**Componentes:**
- [ ] Login/Register
- [ ] Dashboard
- [ ] CRUD interfaces
- [ ] Reportes
- [ ] Gráficos

---

### 8. DevOps/Deployment (1-2 semanas)

- [ ] Docker image
- [ ] Docker Compose
- [ ] CI/CD (GitHub Actions)
- [ ] Oracle database setup
- [ ] SSL/HTTPS
- [ ] Environment secrets

---

## 📊 Dependencias Entre Tareas

```
Authentication ✅
    ↓
Multi-Tenancy ✅
    ↓
CRUD Endpoints (IN PROGRESS)
    ├─→ Area/Dept/Section/Unit
    ├─→ Position/Function
    └─→ Workload/RestTime
    ↓
Validaciones de Negocio
    ↓
Testing
    ↓
Reportes
    ├─→ Enforcement Estricto (Paralelo)
    ├─→ Admin Panel
    ├─→ Frontend
    └─→ DevOps/Deployment
```

---

## 🎯 Timeline Sugerido

### Semana 1: CRUD Endpoints
- Lunes-Miércoles: Crear routers para Area, Dept, Section, Unit
- Miércoles-Viernes: Crear routers para Position, Function
- Viernes: Testing básico

### Semana 2: Workload + Validaciones
- Lunes-Martes: Endpoints Workload/RestTime
- Miércoles-Viernes: Validaciones de negocio

### Semana 3: Testing + Reportes
- Lunes-Martes: Unit tests
- Miércoles-Jueves: Integration tests
- Viernes: Reportes básicos

### Semana 4: Polish + Docs
- Lunes-Martes: Enforcement estricto
- Miércoles-Jueves: Admin panel
- Viernes: Documentación de APIs

### Semanas 5+: Frontend + DevOps

---

## 🔍 Cosas a Verificar

### ✅ Multi-Tenancy
- [x] organization_id en todos los modelos relevantes
- [x] Repositories filtran por org_id
- [x] Services validan org_id
- [x] Endpoints extraen org_id del token
- [ ] **FALTA:** Validaciones en TODOS los endpoints

### ✅ Autenticación
- [x] JWT tokens funcionan
- [x] Passwords hasheados
- [x] Login/Register funciona
- [ ] **FALTA:** Refresh tokens (opcional)

### ✅ Base de Datos
- [x] Migraciones ejecutadas
- [x] Schema normalizado
- [ ] **FALTA:** Índices en production

### ⏳ API
- [x] Endpoints básicos funcionales
- [ ] **FALTA:** Mayoría de endpoints
- [ ] **FALTA:** Errores consistentes
- [ ] **FALTA:** Documentación OpenAPI actualizada

---

## 💡 Tips para Nuevo Desenvolvimiento

### 1. Antes de crear endpoint, crear:
```
1. Schema (Pydantic) en app/schemas/
2. Repository methods en app/repositories/
3. Service methods en app/services/
4. Router en app/api/
```

### 2. Template para nuevo endpoint:
```python
# app/api/new_router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.auth import CurrentUser
from app.services import service
from app.core.multi_tenancy import validate_organization_access

router = APIRouter(prefix="/new-entities", tags=["new"])

@router.get("/")
def list_entities(
    org_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Validar access
    validate_organization_access(
        db, current_user.id, org_id,
        allow_cross_org_for_admin=False
    )
    
    # 2. Llamar service
    entities = service.get_all_entities(db, org_id, skip, limit)
    
    # 3. Retornar
    return entities
```

### 3. Validación multi-tenancy en service:
```python
from app.core.multi_tenancy import (
    validate_cross_org_references,
    MultiTenancyError
)

def create_department(db, org_id, area_id, name):
    # Verificar area pertenece a org
    area = db.query(Area).filter(
        Area.id == area_id,
        Area.organization_id == org_id
    ).first()
    
    if not area:
        raise MultiTenancyError(
            f"Area {area_id} not found in org {org_id}"
        )
    
    # Crear
    dept = Department(
        organization_id=org_id,
        area_id=area_id,
        name=name
    )
    db.add(dept)
    db.commit()
    return dept
```

---

## 📚 Referencias Útiles

| Documento | Para |
|-----------|------|
| MULTI_TENANCY_ENFORCEMENT.md | Entender aislamiento |
| AUTHENTICATION_ARCHITECTURE.md | JWT/Auth |
| USER_CRUD_DOCUMENTATION.md | Ejemplos de CRUD |
| MULTI_TENANCY_QUICK_REFERENCE.md | Copiar/pegar |

---

## ❓ FAQs

**P: ¿Puedo empezar el frontend ahora?**
R: No, espera a que los endpoints estén listos (Semana 2)

**P: ¿Qué database usar?**
R: SQLite para desarrollo, Oracle para producción

**P: ¿Cómo testeo multi-tenancy?**
R: Crea 2 usuarios en orgs diferentes, verifica que no vean datos del otro

**P: ¿Necesito super-admin?**
R: Sí, para fase 1 de enforcement

**P: ¿Qué testing framework usar?**
R: pytest + pytest-asyncio

---

**Última actualización:** 21 de Marzo, 2024
**Próxima revisión:** Luego de completar Prioridad ALTA
