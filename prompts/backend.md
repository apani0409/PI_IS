Using the previously defined project specifications, generate the COMPLETE BACKEND implementation.

# Instructions

Build a fully functional FastAPI backend with the following requirements:

## 1. Project Structure

Generate the full folder structure exactly as defined:

* app/

  * core/
  * db/
  * models/
  * schemas/
  * repositories/
  * services/
  * api/
  * modules/

## 2. Database Setup

* Configure SQLAlchemy with support for SQLite (dev) and Oracle (production-ready)
* Create a database connection module
* Include environment-based configuration
* Use Alembic for migrations

## 3. Models (CRITICAL)

* Implement all database models with proper relationships
* Include:

  * One-to-many relationships
  * Many-to-many relationships (junction tables)
* Add constraints (unique, not null)
* Add indexes where appropriate

## 4. Schemas

* Create Pydantic schemas for:

  * Create
  * Update
  * Response
* Include validation rules

## 5. Authentication System (MANUAL)

* Implement:

  * Password hashing (bcrypt)
  * Login endpoint
  * JWT token generation
  * Token validation
  * Role-based access control

## 6. CRUD Endpoints

Implement full CRUD for:

* Users
* Roles
* Areas
* Departments
* Sections
* Units
* Positions
* Functions
* Workloads

## 7. Business Logic

* Implement service layer logic:

  * Assign functions to positions
  * Calculate total weekly hours
  * Handle extra hours with justification

## 8. Security

* Ensure:

  * No raw SQL queries
  * Input validation everywhere
  * Protected routes using JWT
  * Clean separation of concerns

## 9. Seed Data

* Generate mock data for testing

## 10. Code Quality

* Clean, modular, readable code
* Proper dependency injection
* Comments where necessary

Generate everything step-by-step, file by file.
