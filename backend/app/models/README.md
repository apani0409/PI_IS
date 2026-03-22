"""
Database Models Architecture and Relationships

This document describes the SQLAlchemy models and their relationships.

ENTITY RELATIONSHIPS DIAGRAM:

┌─────────────────────────────────────────────────────────────────────┐
│                     USER MANAGEMENT LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────┐         ┌──────────┐                                  │
│  │  Role   │         │   User   │                                  │
│  ├─────────┤         ├──────────┤                                  │
│  │ id (PK) │◄────────│ id (PK)  │                                  │
│  │ name    │ 1:N     │ username │                                  │
│  └─────────┘         │ email    │                                  │
│                      │ role_id  │                                  │
│                      │ position │◄────────────┐                    │
│                      └──────────┘             │                    │
│                                               │                    │
└───────────────────────────────────────────────┼────────────────────┘
                                                 │
┌─────────────────────────────────────────────────┼────────────────────┐
│                 ORGANIZATIONAL STRUCTURE         │                    │
├─────────────────────────────────────────────────┼────────────────────┤
│                                                 │                    │
│  ┌────────┐     ┌──────────────┐     ┌───────┐ │     ┌──────────┐   │
│  │ Area   │────▶│ Department   │────▶│Section│─┼────▶│   Unit   │   │
│  │ (PK)   │ 1:N │ (PK)         │ 1:N │ (PK) │ │ 1:N │  (PK)    │   │
│  └────────┘     └──────────────┘     └───────┘ │     └──────────┘   │
│                                                 │                    │
└─────────────────────────────────────────────────┼────────────────────┘
                                                  │
┌──────────────────────────────────────────────────┼────────────────────┐
│                   POSITION MANAGEMENT             │                    │
├──────────────────────────────────────────────────┼────────────────────┤
│                                                  │                    │
│                                    ┌─────────────▼──────┐              │
│    ┌──────────────┐               │    Position        │              │
│    │ PositionType │────────────▶  │    (puestos)       │              │
│    │   (types)    │ 1:N           │                    │              │
│    └──────────────┘               └────────┬───────────┘              │
│                                            │                         │
│                                            │ M:N                    │
│                                      ┌─────▼──────────────┐          │
│                                      │ position_functions │          │
│                                      │ (junction table)   │          │
│                                      └─────┬──────────────┘          │
│                                            │                         │
│                                            ▼                         │
│                                    ┌────────────────┐                 │
│                                    │   Function     │                 │
│                                    │                │                 │
│                                    └────────────────┘                 │
│                                                                       │
└───────────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────────┐
│                      WORKLOAD TRACKING                                │
├───────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌────────┐     ┌──────────┐      ┌──────────────┐                  │
│  │ User   │────▶│ Workload │◀────▶│  Function    │                  │
│  │        │ 1:N │ (Carga)  │ M:1  │              │                  │
│  └────────┘     └──────────┘      └──────────────┘                  │
│                                                                       │
│         Workload tracks:                                             │
│         - normal_hours (per week per function)                       │
│         - extra_hours (with justification)                           │
│         - manager_aware (boolean)                                    │
│                                                                       │
│  ┌────────┐     ┌──────────┐                                        │
│  │ User   │────▶│ RestTime │                                        │
│  │        │ 1:N │          │                                        │
│  └────────┘     └──────────┘                                        │
│                                                                       │
│         RestTime tracks (per week):                                  │
│         - coffee_hours                                               │
│         - lunch_hours                                                │
│         - permission_hours                                           │
│                                                                       │
└───────────────────────────────────────────────────────────────────────┘


MODELS DESCRIPTION:

═══════════════════════════════════════════════════════════════════════

1. ROLE (app/models/user.py)
   Table: roles
   Represents user roles in the system (admin, user)
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, Unique, NOT NULL)
   - description (String)
   
   Relationships:
   - users: One-to-Many with User (1:N)

═══════════════════════════════════════════════════════════════════════

2. USER (app/models/user.py)
   Table: users
   Represents system users who manage workloads
   
   Columns:
   - id (Integer, Primary Key)
   - username (String, Unique, NOT NULL)
   - email (String, Unique, NOT NULL)
   - password_hash (String, NOT NULL)
   - full_name (String, NOT NULL)
   - is_active (Boolean, Default: True)
   - is_password_temp (Boolean, Default: True)
   - role_id (Foreign Key → Role.id, NOT NULL)
   - position_id (Foreign Key → Position.id, NULLABLE)
   - created_at (DateTime, Default: UTC now)
   - updated_at (DateTime, Default: UTC now, Auto-Update)
   
   Relationships:
   - role: Many-to-One with Role (N:1)
   - position: Many-to-One with Position (N:1, Optional)
   - workloads: One-to-Many with Workload (1:N)
   - rest_times: One-to-Many with RestTime (1:N)

═══════════════════════════════════════════════════════════════════════

3. AREA (app/models/organization.py)
   Table: areas
   Represents organizational areas
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, Unique, NOT NULL)
   - description (String)
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - departments: One-to-Many with Department (1:N)

═══════════════════════════════════════════════════════════════════════

4. DEPARTMENT (app/models/organization.py)
   Table: departments
   Represents departments within areas
   Unique constraint on (area_id, name) - composite unique constraint
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, NOT NULL)
   - description (String)
   - area_id (Foreign Key → Area.id, NOT NULL)
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - area: Many-to-One with Area (N:1)
   - sections: One-to-Many with Section (1:N)

═══════════════════════════════════════════════════════════════════════

5. SECTION (app/models/organization.py)
   Table: sections
   Represents sections within departments
   Unique constraint on (department_id, name) - composite unique constraint
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, NOT NULL)
   - description (String)
   - department_id (Foreign Key → Department.id, NOT NULL)
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - department: Many-to-One with Department (N:1)
   - units: One-to-Many with Unit (1:N)

═══════════════════════════════════════════════════════════════════════

6. UNIT (app/models/organization.py)
   Table: units
   Represents units within sections
   Unique constraint on (section_id, name) - composite unique constraint
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, NOT NULL)
   - description (String)
   - section_id (Foreign Key → Section.id, NOT NULL)
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - section: Many-to-One with Section (N:1)

═══════════════════════════════════════════════════════════════════════

7. POSITIONTYPE (app/models/position.py)
   Table: position_types
   Represents types of positions (e.g., full-time, part-time, contractor)
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, Unique, NOT NULL)
   - description (String)
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - positions: One-to-Many with Position (1:N)

═══════════════════════════════════════════════════════════════════════

8. POSITION (app/models/position.py)
   Table: positions
   Represents job positions/puestos
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, Unique, NOT NULL)
   - description (String)
   - position_type_id (Foreign Key → PositionType.id, NOT NULL)
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - position_type: Many-to-One with PositionType (N:1)
   - users: One-to-Many with User (1:N)
   - functions: Many-to-Many with Function (M:N, via position_functions)

═══════════════════════════════════════════════════════════════════════

9. FUNCTION (app/models/function.py)
   Table: functions
   Represents organizational functions/tasks
   
   Columns:
   - id (Integer, Primary Key)
   - name (String, Unique, NOT NULL)
   - description (String)
   - function_type (String, NOT NULL) - e.g., 'administrative', 'technical'
   - frequency (String, NOT NULL) - e.g., 'daily', 'weekly', 'monthly'
   - created_at (DateTime)
   - updated_at (DateTime)
   
   Relationships:
   - positions: Many-to-Many with Position (M:N, via position_functions)

═══════════════════════════════════════════════════════════════════════

10. POSITION_FUNCTIONS (app/models/position.py)
    Table: position_functions
    Junction table for Position ↔ Function many-to-many relationship
    
    Columns:
    - position_id (Foreign Key → Position.id, Primary Key)
    - function_id (Foreign Key → Function.id, Primary Key)
    
    Purpose: Allows associating multiple functions to a position

═══════════════════════════════════════════════════════════════════════

11. WORKLOAD (app/models/workload.py)
    Table: workloads
    Tracks user hours per function per week
    Unique constraint on (user_id, function_id, week_date)
    
    Columns:
    - id (Integer, Primary Key)
    - user_id (Foreign Key → User.id, NOT NULL)
    - function_id (Foreign Key → Function.id, NOT NULL)
    - week_date (Date, NOT NULL) - Date of start of week
    - normal_hours (Float, Default: 0.0)
    - extra_hours (Float, Default: 0.0)
    - justification (String) - Justification for extra hours
    - manager_aware (Boolean, Default: False)
    - created_at (DateTime)
    - updated_at (DateTime)
    
    Relationships:
    - user: Many-to-One with User (N:1)
    - function: Many-to-One with Function (N:1)
    
    Note: One workload entry per (user, function, week)

═══════════════════════════════════════════════════════════════════════

12. RESTTIME (app/models/workload.py)
    Table: rest_times
    Tracks rest hours (coffee, lunch, permissions) per week
    Unique constraint on (user_id, week_date)
    
    Columns:
    - id (Integer, Primary Key)
    - user_id (Foreign Key → User.id, NOT NULL)
    - week_date (Date, NOT NULL) - Date of start of week
    - coffee_hours (Float, Default: 0.0)
    - lunch_hours (Float, Default: 0.0)
    - permission_hours (Float, Default: 0.0)
    - created_at (DateTime)
    - updated_at (DateTime)
    
    Relationships:
    - user: Many-to-One with User (N:1)
    
    Note: One rest time entry per (user, week)


NORMALIZATION (3NF COMPLIANCE):

✓ First Normal Form (1NF): All attributes contain atomic (indivisible) values
✓ Second Normal Form (2NF): All non-key attributes are fully dependent on the primary key
✓ Third Normal Form (3NF): No transitive dependencies between non-key attributes

Examples:
- Department.area_id prevents data duplication (Area details not stored in Department)
- Position.position_type_id prevents position type duplication
- position_functions junction table eliminates many-to-many anomalies
- Workload and RestTime use date ranges instead of hardcoding weeks

"""
