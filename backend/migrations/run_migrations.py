"""
Run all database migrations
"""
import os
import sys
import importlib.util

def run_migrations():
    """Run all migration scripts in order"""
    migrations_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Get all migration files
    migration_files = sorted([
        f for f in os.listdir(migrations_dir)
        if f.endswith('.py') and f[0].isdigit() and f != 'run_migrations.py'
    ])
    
    if not migration_files:
        print("No migration files found.")
        return
    
    print(f"Found {len(migration_files)} migration(s) to run:\n")
    
    for migration_file in migration_files:
        print(f"Running migration: {migration_file}")
        migration_path = os.path.join(migrations_dir, migration_file)
        
        try:
            # Load and execute the migration module
            spec = importlib.util.spec_from_file_location("migration", migration_path)
            migration_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(migration_module)
            
            # Call the migrate function
            if hasattr(migration_module, 'migrate'):
                migration_module.migrate()
            else:
                print(f"  ⚠ Warning: {migration_file} does not have a migrate() function")
            
            print()
            
        except Exception as e:
            print(f"  ✗ Error running {migration_file}: {e}")
            print()
    
    print("Migration process completed.")

if __name__ == "__main__":
    run_migrations()
