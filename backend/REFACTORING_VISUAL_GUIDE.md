"""
VISUAL REFERENCE - BEFORE & AFTER REFACTORING
═══════════════════════════════════════════════════════════════════════════════

MODEL COUNT COMPARISON
───────────────────────────────────────────────────────────────────────────────

BEFORE:
├─ Role
├─ User
├─ Area
├─ Department
├─ Section
├─ Unit
├─ PositionType
├─ Position
├─ Function
├─ Workload
├─ RestTime
└─ position_functions (junction table)
   
Total: 12 models

AFTER:
├─ Role (unchanged)
├─ User (modified)
├─ Area (unchanged)
├─ Department (unchanged)
├─ Section (unchanged)
├─ Unit (modified)
├─ PositionType (unchanged)
├─ Position (modified) ◄─ NEW: unit_id FK
├─ Function (modified) ◄─ REFACTORED: removed strings
├─ FunctionType (NEW) ◄─ NEW reference table
├─ Frequency (NEW) ◄─ NEW reference table
├─ Workload (modified) ◄─ NEW: status_id FK
├─ WorkloadStatus (NEW) ◄─ NEW reference table
├─ RestTime (unchanged)
└─ position_functions (unchanged)

Total: 15 models (12 original + 3 new reference tables)


═══════════════════════════════════════════════════════════════════════════════

DATABASE RELATIONSHIP DIAGRAM - BEFORE
───────────────────────────────────────────────────────────────────────────────

┌─────────────────────────────────────────────────────────────────────────────┐
│                          BEFORE REFACTORING                                 │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                    USER MANAGEMENT                  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────────┐             ┌──────────┐              │
│  │  Role   │             │   User   │              │
│  │ (types) │─────────────│(people)  │              │
│  └─────────┘ 1:N         │ ❌ pos=null
│                          └──────────┘              │
│                                                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│              ORGANIZATIONAL STRUCTURE               │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Area ──1:N──> Department ──1:N──> Section ──1:N──> Unit
│                                                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                POSITION MANAGEMENT                  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐                                   │
│  │PositionType │                                   │
│  │  (types)    │                                   │
│  └──────┬───────┘                                  │
│         │ 1:N                                       │
│         ▼                                           │
│  ┌─────────────────────────────────┐                │
│  │      Position (puestos)         │                │
│  │ - name (Unique globally) ◄─ ISSUE
│  │ - NO organizational link         │                │
│  └─────────────────────────────────┘                │
│         │                                           │
│         └──────────────────┐                        │
│                            │ M:N                   │
│                    ┌───────▼──────────────────┐    │
│                    │ position_functions       │    │
│                    │ (junction table)         │    │
│                    └───────┬──────────────────┘    │
│                            │                       │
│                            ▼                       │
│                    ┌────────────────────┐          │
│                    │   Function         │          │
│                    │ - function_type    │          │
│                    │   (String) ◄─ ISSUE
│                    │ - frequency        │          │
│                    │   (String) ◄─ ISSUE
│                    └────────────────────┘          │
│                                                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│               WORKLOAD TRACKING                     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  User ──1:N──> Workload ◄─── Function              │
│                │                                   │
│                ├─ normal_hours                     │
│                ├─ extra_hours                      │
│                ├─ justification                    │
│                └─ manager_aware (Boolean) ◄─ LIMITED
│                                                     │
│  User ──1:N──> RestTime                            │
│                ├─ coffee_hours                     │
│                ├─ lunch_hours                      │
│                └─ permission_hours                 │
│                                                     │
└─────────────────────────────────────────────────────┘

ISSUES VISIBLE:
❌ Function_type and frequency as free-text strings
❌ Position has no organizational location
❌ User.position can be NULL
❌ Workload approval limited to boolean


═══════════════════════════════════════════════════════════════════════════════

DATABASE RELATIONSHIP DIAGRAM - AFTER
───────────────────────────────────────────────────────────────────────────────

┌─────────────────────────────────────────────────────┐
│                  AFTER REFACTORING                  │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│                 USER MANAGEMENT                     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌─────────┐             ┌──────────┐              │
│  │  Role   │             │   User   │              │
│  │(types)  │─────────────│ (people) │              │
│  └─────────┘ 1:N         │ ✓ pos=FK│
│                          │ NOT NULL│
│                          └──┬───────┘              │
│                             │ 1:N                 │
│                             │ FK                  │
│                             ▼                     │
│                       ┌─────────────┐             │
│                       │  Position   │             │
│                       │(from org.ul) │           │
│                       └─────────────┘             │
│                                                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│             ORGANIZATIONAL STRUCTURE               │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Area ──1:N──> Department ──1:N──> Section ──1:N──> Unit
│                                                    │
│                                                    │ 1:N
│                                                    │ NEW
│                                                    ▼
│                                            ┌──────────────┐
│                                            │  Position    │
│                                            │(in unit) ✓   │
│                                            │UNIQUE(unit,
│                                            │name) ✓       │
│                                            └──────────────┘
│                                                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│              POSITION MANAGEMENT                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐                                   │
│  │PositionType │                                   │
│  │  (types)    │                                   │
│  └──────┬───────┘                                  │
│         │ 1:N                                       │
│         ▼                                           │
│  ┌─────────────────────────────────┐                │
│  │      Position (puestos)         │                │
│  │ - name (Unique per unit) ✓       │                │
│  │ - unit_id (FK → Unit) ✓ NEW      │                │
│  └─────┬───────────────────────────┘                │
│        │                                           │
│        └──────────────────┐                        │
│                           │ M:N                   │
│                   ┌───────▼──────────────────┐    │
│                   │ position_functions       │    │
│                   │ (junction table)         │    │
│                   └───────┬──────────────────┘    │
│                           │                       │
│                           ▼                       │
│                   ┌────────────────────┐          │
│                   │   Function         │          │
│                   │ - function_type_id │ ✓ NEW    │
│                   │   (FK →Function    │          │
│                   │    Type) ✓         │          │
│                   │ - frequency_id     │ ✓ NEW    │
│                   │   (FK → Frequency) │          │
│                   └──┬─────────────────┘          │
│                      │                            │
│        ┌─────────────┴──────────────┐             │
│        ▼                            ▼             │
│    ┌────────────────┐        ┌──────────────┐    │
│    │ FunctionType   │        │ Frequency    │    │
│    │(admin, tech..) │        │(daily, wkly) │    │
│    │✓ NEW TABLE     │        │✓ NEW TABLE   │    │
│    └────────────────┘        └──────────────┘    │
│                                                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│              WORKLOAD TRACKING                      │
├─────────────────────────────────────────────────────┤
│                                                     │
│  User ──1:N──> Workload ◄─── Function              │
│                │              │                   │
│                ├─ normal_hours │                   │
│                ├─ extra_hours  │                   │
│                ├─ justif.      │                   │
│                │               │                   │
│                ├─ status_id    ◄─ ✓ NEW FK        │
│                │   (approval)  │   (to Workload   │
│                │               │    Status)       │
│                ├─ manager_aware│ ✓ NOW NOTES      │
│                │   (notes)     │                   │
│                │               │                   │
│                └─────────┬─────┘                   │
│                          │ FK                      │
│                          ▼                         │
│                  ┌────────────────────┐            │
│                  │ WorkloadStatus     │            │
│                  │ ✓ NEW TABLE        │            │
│                  │ - submitted        │            │
│                  │ - approved         │            │
│                  │ - rejected         │            │
│                  │ - acknowledged     │            │
│                  └────────────────────┘            │
│                                                     │
│  User ──1:N──> RestTime                            │
│                ├─ coffee_hours                     │
│                ├─ lunch_hours                      │
│                └─ permission_hours                 │
│                                                     │
└─────────────────────────────────────────────────────┘

IMPROVEMENTS VISIBLE:
✓ Function types and frequencies are reference tables
✓ Position is scoped to organizational units
✓ User.position is mandatory (NOT NULL)
✓ Workload has full status tracking
✓ All string fields eliminated (except descriptions)


═══════════════════════════════════════════════════════════════════════════════

FOREIGN KEY CHANGES SUMMARY
───────────────────────────────────────────────────────────────────────────────

NEW Foreign Keys Added:

1. Function Model:
   ├─ function_type_id (FK → FunctionType.id) ◄─ NEW
   └─ frequency_id (FK → Frequency.id) ◄─ NEW

2. Position Model:
   └─ unit_id (FK → Unit.id) ◄─ NEW

3. User Model:
   └─ position_id: changed from NULLABLE → NOT NULL ◄─ UPDATED

4. Workload Model:
   └─ status_id (FK → WorkloadStatus.id) ◄─ NEW

TOTAL NEW FKs: 4
TOTAL FK UPDATES: 1


═══════════════════════════════════════════════════════════════════════════════

UNIQUE CONSTRAINT CHANGES
───────────────────────────────────────────────────────────────────────────────

CHANGED:
Position.name:
  BEFORE: UNIQUE (globally) ◄─ Allowed same name in different units
  AFTER:  UNIQUE(unit_id, name) ◄─ Allows same name per unit

REASON: Position "Manager" can exist in different units


═══════════════════════════════════════════════════════════════════════════════

RELATIONSHIP NAVIGATION - EXAMPLES
───────────────────────────────────────────────────────────────────────────────

BEFORE:
├─ user.role.name
├─ user.position ◄─ Could be NULL
├─ position.position_type.name
├─ function.positions (M:N relationship)
└─ workload.function ◄─ No status info

AFTER:
├─ user.role.name
├─ user.position.name (guaranteed, NOT NULL)
├─ user.position.unit.section.department.area (full hierarchy)
├─ position.position_type.name
├─ position.unit.name (NEW)
├─ function.function_type.name (NEW, no string comparison)
├─ function.frequency.name (NEW, no string comparison)
├─ function.positions (M:N relationship)
├─ workload.status.name (NEW, no boolean confusion)
├─ workload.user.position.unit (NEW, direct access)
└─ workload.function.function_type (NEW)

Code Example:

# BEFORE (string comparison - error-prone):
if workload.function.function_type == 'administrative':
    # Risk: typos, inconsistency
    pass

# AFTER (reference lookup - safe):
if workload.function.function_type.name == 'administrative':
    # Safe: enforced by FK
    pass

# BETTER (direct ID comparison):
if workload.function.function_type_id == 1:  # ID from DB
    pass


═══════════════════════════════════════════════════════════════════════════════

NORMALIZATION FORM COMPARISON
───────────────────────────────────────────────────────────────────────────────

1NF (Atomic Values):
┌──────────────────────────────────────────────┐
│ BEFORE                    │ AFTER             │
├──────────────────────────────────────────────┤
│ ❌ Function.function_type │ ✅ All atomic     │
│    (string, not atomic)   │ (all FKs)         │
│ ❌ Function.frequency     │                   │
│    (string, not atomic)   │                   │
│ ✅ All others             │                   │
└──────────────────────────────────────────────┘

2NF (No Partial Dependencies):
┌──────────────────────────────────────────────┐
│ BEFORE                    │ AFTER             │
├──────────────────────────────────────────────┤
│ ❌ Position dependent on  │ ✅ All attributes │
│    being in some unit     │ fully depend on   │
│    (implicit)             │ PK (explicit FK)  │
│ ⚠️  User.position can be  │                   │
│     NULL (inconsistent)   │                   │
│ ✅ All others             │                   │
└──────────────────────────────────────────────┘

3NF (No Transitive Dependencies):
┌──────────────────────────────────────────────┐
│ BEFORE                    │ AFTER             │
├──────────────────────────────────────────────┤
│ ⚠️  Function dependent on │ ✅ No transitive  │
│     indirect attributes   │ dependencies      │
│     (type/frequency)      │ (all direct)      │
│ ✅ All others             │                   │
└──────────────────────────────────────────────┘

BCNF (Every determinant is a candidate key):
┌──────────────────────────────────────────────┐
│ BEFORE                    │ AFTER             │
├──────────────────────────────────────────────┤
│ ❌ Function model         │ ✅ Fully BCNF     │
│    violates BCNF          │ compliant         │
│    (string = determinant) │                   │
│ ✅ All others             │                   │
└──────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════

END OF VISUAL REFERENCE
═══════════════════════════════════════════════════════════════════════════════
"""
