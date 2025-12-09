
"""
Database Update Script
Consolidates previous migrations to ensure database schema is up to date.
"""
import sys
import os
import sqlite3
import logging
from pathlib import Path

# Add backend directory to path to import app modules
# Calculate project root relative to this script: backend/scripts/update_db.py
CURRENT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = CURRENT_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent

sys.path.append(str(BACKEND_DIR))

# Import database configuration
try:
    from app.models.database import engine, Base, DATABASE_URL
except ImportError:
    # Fallback if run from different location
    sys.path.append(str(PROJECT_ROOT / "backend"))
    from app.models.database import engine, Base, DATABASE_URL

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def update_schema():
    """Update database schema with missing columns and indexes"""
    
    # Extract path from SQLite URL (sqlite:///path/to/db)
    if DATABASE_URL.startswith("sqlite:///"):
        db_path = DATABASE_URL.replace("sqlite:///", "")
    else:
        logger.error(f"Unsupported database URL format: {DATABASE_URL}")
        return

    if not os.path.exists(db_path):
        logger.info(f"Database not found at {db_path}. It will be created by create_all.")
    else:
        logger.info(f"Updating database at {db_path}...")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            # 1. Update 'history' table
            try:
                cursor.execute("PRAGMA table_info(history)")
                columns = [col[1] for col in cursor.fetchall()]
                if columns and 'result_data' not in columns:
                    logger.info("Adding 'result_data' column to 'history' table...")
                    cursor.execute("ALTER TABLE history ADD COLUMN result_data TEXT")
            except Exception as e:
                logger.warning(f"Error checking history table: {e}")

            # 2. Update 'favorites' table
            try:
                cursor.execute("PRAGMA table_info(favorites)")
                columns = [col[1] for col in cursor.fetchall()]
                if columns and 'item_data' not in columns:
                    logger.info("Adding 'item_data' column to 'favorites' table...")
                    cursor.execute("ALTER TABLE favorites ADD COLUMN item_data TEXT")
            except Exception as e:
                logger.warning(f"Error checking favorites table: {e}")
                
            conn.commit()
            logger.info("Column updates completed.")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Schema update failed: {e}")
        finally:
            conn.close()

    # 3. Ensure all tables and indexes exist (using SQLAlchemy)
    # This handles index creation and new table creation
    logger.info("Verifying tables and indexes...")
    try:
        # Import all models to ensure they are registered with Base
        from app.models import (
            Project, Analysis, Innovation, Document, 
            History, Favorite, FavoriteFolder
        )
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema verification completed successfully.")
    except Exception as e:
        logger.error(f"SQLAlchemy create_all failed: {e}")

if __name__ == "__main__":
    update_schema()
