You are a senior full-stack software engineer. Generate a complete, production-ready web application based on the following specifications.

# 📌 Project: Administrative Workload Management System

A web application for managing administrative workloads in an organization. Users can register their working hours per function, and administrators manage organizational structures, roles, and reports.

---

# ⚙️ Tech Stack (STRICT REQUIREMENT)

## Backend

* FastAPI (Python)
* SQLAlchemy ORM (must be Oracle-compatible)
* Database driver: oracledb (Oracle)
* Migrations: Alembic
* Validation: Pydantic

## Frontend

* Vue 3 (Composition API)
* Vite
* State management: Pinia
* Routing: Vue Router
* Styling: TailwindCSS
* HTTP client: Axios

## Database Strategy

* Development: SQLite
* Production-ready: Oracle
* The system must be designed so switching from SQLite to Oracle requires minimal changes

---

# 🧱 Architecture (MANDATORY)

Use a layered and modular architecture:

## Backend Layers

* API Layer (FastAPI routers)
* Service Layer (business logic)
* Repository Layer (data access)
* Models (SQLAlchemy ORM)
* Schemas (Pydantic validation)

## Folder Structure

backend/

* app/

  * main.py
  * core/ (config, security, utils)
  * db/ (connection, session, base)
  * models/
  * schemas/
  * repositories/
  * services/
  * api/
  * modules/ (users, roles, organization, workloads, reports)

## Frontend Structure

frontend/

* src/

  * components/
  * views/
  * router/
  * stores/ (Pinia)
  * services/ (API calls)
  * layouts/
  * assets/

---

# 🔐 Authentication & Security (CRITICAL REQUIREMENT)

Authentication MUST be implemented manually (no external auth providers).

## Required Implementation

* Password hashing using bcrypt
* JWT-based authentication
* Token expiration handling
* Role-based access control (admin/user)

## Security Rules

* NEVER use raw SQL queries
* ALWAYS use SQLAlchemy ORM
* Validate all inputs using Pydantic
* Prevent SQL Injection, XSS, and common vulnerabilities
* Implement secure password storage (hashed only)
* Enforce authentication on protected routes

---

# 👥 Functional Requirements

## User Management

* Admin can create users
* Assign roles (admin or user)
* Assign temporary password (must be changed)
* Login system with JWT
* Users can view and update their data

## Organizational Structure (CRUD required)

* Areas
* Departments (linked to areas)
* Sections (linked to departments)
* Units (linked to sections)

## Positions and Roles

* Positions (puestos)
* Position types
* Assign position to user

## Functions Management

* Functions (name, description, type, frequency)
* Assign functions to positions (many-to-many)

## Workload Management

* Users assign hours to functions
* Add new functions if not موجود
* Track:

  * normal hours
  * extra hours (with justification)
* Indicate if manager is aware
* Define work schedule and working hours

## Rest Time Tracking

* Track weekly hours for:

  * coffee
  * lunch
  * permissions

## Calculations

* Automatically calculate total weekly hours

---

# 🗄️ Database Design (STRICT REQUIREMENTS)

* Must be fully normalized (3NF)
* Use foreign keys for all relationships
* Use junction tables for many-to-many relationships
* Add indexes on frequently queried fields

## Core Entities

* User
* Role
* Area
* Department
* Section
* Unit
* Position
* PositionType
* Function
* Workload (Carga)
* RestTime
* PositionFunction (junction table)

---

# 📊 Reports

* Generate PDF reports
* Generate Excel (.xlsx) reports
* Users can export their workload report
* Admins can generate global reports

---

# 🎨 Frontend Requirements

* Responsive design (mobile + desktop)
* Clean and modern UI
* Forms with real-time validation
* Error handling with user-friendly messages
* Dashboard with charts (workload visualization)
* Consistent design system (colors, typography)

---

# ⚡ Performance & Scalability

* Support at least 100 concurrent users
* Use pagination for large lists
* Optimize database queries
* Follow modular architecture for scalability

---

# 📦 Deliverables

Generate:

* Complete backend structure
* Complete frontend structure
* SQLAlchemy models
* Pydantic schemas
* API endpoints (CRUD + auth)
* JWT authentication system (manual implementation)
* Example seed/mock data
* Ready-to-run project setup
* Configuration ready to switch from SQLite to Oracle
* Clean, maintainable, production-level code

---

# ❗ Additional Constraints

* Do NOT use third-party authentication systems (Firebase, Auth0, etc.)
* Do NOT use raw SQL queries
* Code must follow best practices and be well structured
* Ensure separation of concerns across layers

---

Generate the project step-by-step with clear structure and explanations where necessary.
