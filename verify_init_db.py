import sys
from pathlib import Path
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add backend to sys.path
backend_path = Path.cwd() / "backend"
sys.path.append(str(backend_path))

try:
    print("Importing init_db...")
    from app.models.database import init_db, DATABASE_URL
    print(f"DATABASE_URL: {DATABASE_URL}")
    
    print("Running init_db()...")
    init_db()
    print("init_db() completed successfully.")
    
    # Verify table existence
    from sqlalchemy import create_engine, inspect
    engine = create_engine(DATABASE_URL)
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"Tables found: {tables}")
    
    if "projects" in tables and "history" in tables:
        print("SUCCESS: Core tables found.")
    else:
        print("WARNING: Core tables missing.")

except Exception as e:
    print(f"FAILED: {e}")
    import traceback
    traceback.print_exc()
