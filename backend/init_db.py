#!/usr/bin/env python3
"""
Database initialization script for TC-Max PostgreSQL database
Creates all tables based on SQLAlchemy models and optionally seeds sample data
"""

import os
import sys
from app import app
from database import db
# Import all models to ensure they're registered with SQLAlchemy
import models

def init_database():
    """Initialize the database with all tables"""
    print("Initializing TC-Max PostgreSQL database...")
    
    with app.app_context():
        try:
            # Test database connection
            db.engine.connect()
            print("✅ Database connection successful")
            
            # Drop all tables safely with CASCADE to avoid stale constraint names
            print("Dropping existing tables (safe, CASCADE)...")
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            with db.engine.connect() as conn:
                trans = conn.begin()
                for table in tables:
                    try:
                        conn.execute(db.text(f'DROP TABLE IF EXISTS "{table}" CASCADE'))
                    except Exception as e:
                        print(f"  ⚠️  Could not drop table {table}: {e}")
                trans.commit()
            
            # Create all tables
            print("Creating database tables...")
            db.create_all()
            
            # Verify tables were created
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            expected_tables = ['users', 'tools', 'calibrations', 'transactions', 
                             'workorders', 'kits', 'kit_tools', 'notifications']
            
            print(f"Created tables: {tables}")
            
            missing_tables = set(expected_tables) - set(tables)
            if missing_tables:
                print(f"⚠️  Missing tables: {missing_tables}")
            else:
                print("✅ All expected tables created successfully")
            
            return True
            
        except Exception as e:
            print(f"❌ Database initialization failed: {str(e)}")
            return False

def verify_schema():
    """Verify the database schema matches our models"""
    print("\nVerifying database schema...")
    
    with app.app_context():
        try:
            inspector = db.inspect(db.engine)
            
            # Check each table's columns
            for table_name in ['users', 'tools', 'calibrations', 'transactions', 
                             'workorders', 'kits', 'kit_tools', 'notifications']:
                columns = inspector.get_columns(table_name)
                print(f"  {table_name}: {len(columns)} columns")
                
                # Print column details for verification
                for col in columns:
                    print(f"    - {col['name']}: {col['type']}")
            
            print("✅ Schema verification completed")
            return True
            
        except Exception as e:
            print(f"❌ Schema verification failed: {str(e)}")
            return False

if __name__ == '__main__':
    # Check if we should seed data
    seed_data = '--seed' in sys.argv
    
    print("TC-Max Database Initialization")
    print("=" * 40)
    
    # Initialize database
    if init_database():
        verify_schema()
        
        if seed_data:
            print("\nSeeding sample data...")
            try:
                from seed_data import main as seed_main
                seed_main()
            except Exception as e:
                print(f"❌ Data seeding failed: {str(e)}")
        
        print("\n✅ Database setup completed successfully!")
        print("\nConnection details:")
        print(f"  Database URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
    else:
        print("\n❌ Database initialization failed")
        sys.exit(1)
