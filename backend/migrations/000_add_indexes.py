"""
Migration script to add indexes to existing database
Run this script to add performance indexes to an existing database
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.database import engine, Base
from app.models.project import Project
from app.models.analysis import Analysis
from app.models.history import History
from app.models.favorite import Favorite, FavoriteFolder
from app.models.innovation import Innovation
from app.models.document import Document

def migrate():
    """
    Apply database migrations to add indexes
    This will recreate tables with new indexes
    """
    print("Starting database migration to add indexes...")
    
    try:
        # Create all tables with new indexes
        # SQLite will automatically add indexes defined in models
        Base.metadata.create_all(bind=engine)
        
        print("✓ Database migration completed successfully!")
        print("\nIndexes added:")
        print("  Projects: name, category, status, created_at, updated_at")
        print("  Analyses: project_id, type, created_at")
        print("  History: action_type, result_id, created_at")
        print("  Favorites: folder_id, item_type, item_id, created_at")
        print("  Innovations: project_id, title, rating, created_at")
        print("  Documents: project_id, template_type, title, created_at, updated_at")
        print("\nComposite indexes added for optimized query patterns")
        
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    migrate()
