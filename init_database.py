
import os
import sys
from pathlib import Path

# Fix path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

# Configure logging first
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

print("=== Starting Database Initialization ===")

try:
    # Import core config
    from app.core import config
    db_url = config.get_database_url()
    print(f"Database URL: {db_url}")

    # Initialize DB
    from app.db.session import init_db, check_connection
    
    print("\n=== Calling init_db() ===")
    init_db()
    
    print("\n=== Checking connection ===")
    success, error_msg = check_connection()
    if success:
        print("✅ Database connection successful!")
    else:
        print(f"❌ Database connection failed: {error_msg}")
        
    # List tables
    from sqlalchemy import create_engine, text
    engine = create_engine(db_url)
    with engine.connect() as conn:
        if "sqlite" in db_url:
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
        else:
            result = conn.execute(text("SHOW TABLES"))
            
        tables = [row[0] for row in result]
        print(f"\n✅ Found {len(tables)} tables:")
        for table in tables:
            print(f"  - {table}")
            
except Exception as e:
    print(f"\n❌ Error: {type(e).__name__}: {e}")
    import traceback
    print("\nStack trace:")
    traceback.print_exc()

print("\n=== Done ===")
