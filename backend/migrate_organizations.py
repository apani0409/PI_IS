#!/usr/bin/env python3
"""Database migration to add organization support to existing database."""
import sys
sys.path.insert(0, '/home/sandro/Dev/UCR/PI_IS/backend')

from sqlalchemy import text
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models.organization import Organization

def migrate_database():
    """Migrate database to add organization support."""
    db = SessionLocal()
    
    try:
        # Check if organizations table exists
        inspector = db.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='organizations'")
        ).first()
        
        if not inspector:
            print("Creating organizations table...")
            Base.metadata.create_all(bind=engine, tables=[Organization.__table__])
            print("✅ Organizations table created")
        else:
            print("✅ Organizations table already exists")
        
        # Check if users.organization_id column exists
        columns = db.execute(
            text("PRAGMA table_info(users)")
        ).fetchall()
        
        col_names = [col[1] for col in columns]
        
        if 'organization_id' not in col_names:
            print("Adding organization_id column to users table...")
            
            # Check if there's any data in the database
            user_count = db.execute(text("SELECT COUNT(*) FROM users")).scalar()
            
            if user_count == 0:
                # No users, safe to add non-null column
                db.execute(text("ALTER TABLE users ADD COLUMN organization_id INTEGER NOT NULL DEFAULT 1"))
                print("✅ organization_id column added to users table (with default value 1)")
            else:
                # Users exist, create with default
                db.execute(text("ALTER TABLE users ADD COLUMN organization_id INTEGER DEFAULT 1"))
                db.execute(text("UPDATE users SET organization_id = 1 WHERE organization_id IS NULL"))
                print("✅ organization_id column added to users table")
            
            db.commit()
        else:
            print("✅ organization_id column already exists in users table")
        
        # Create default organization if none exists
        org_count = db.execute(text("SELECT COUNT(*) FROM organizations")).scalar()
        
        if org_count == 0:
            print("Creating default organization...")
            db.execute(
                text("""
                    INSERT INTO organizations (name, code, description, created_at, updated_at)
                    VALUES ('Default Organization', 'DEFAULT-001', 'Default organization for existing users', datetime('now'), datetime('now'))
                """)
            )
            db.commit()
            print("✅ Default organization created (ID: 1)")
        else:
            print(f"✅ Organizations exist: {org_count} found")
        
        # Check and update Area model with organization_id
        area_columns = db.execute(text("PRAGMA table_info(areas)")).fetchall()
        area_col_names = [col[1] for col in area_columns]
        
        if 'organization_id' not in area_col_names:
            print("Adding organization_id column to areas table...")
            db.execute(text("ALTER TABLE areas ADD COLUMN organization_id INTEGER DEFAULT 1"))
            db.execute(text("UPDATE areas SET organization_id = 1 WHERE organization_id IS NULL"))
            db.commit()
            print("✅ organization_id column added to areas table")
        else:
            print("✅ organization_id column already exists in areas table")
        
        print("\n✅ Database migration completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Migration error: {str(e)}")
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    success = migrate_database()
    sys.exit(0 if success else 1)
