"""
Migration script to add item_data column to favorites table
"""
import sqlite3
import os

def migrate():
    db_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'database.db')
    
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if column already exists
        cursor.execute("PRAGMA table_info(favorites)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'item_data' not in columns:
            print("Adding item_data column to favorites table...")
            cursor.execute("ALTER TABLE favorites ADD COLUMN item_data TEXT")
            conn.commit()
            print("✓ Migration completed successfully")
        else:
            print("✓ Column item_data already exists, skipping migration")
            
    except Exception as e:
        print(f"✗ Migration failed: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
