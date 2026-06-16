
import sys
from pathlib import Path

# Add the project directory to the Python path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

# Configure logging
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    # Import and test init_db
    logger.info("=== Testing database initialization ===")
    
    from app.db.session import init_db, check_connection
    from app.core import config
    
    logger.info(f"Database URL: {config.get_database_url()}")
    
    # Initialize the database
    logger.info("Calling init_db()...")
    init_db()
    
    logger.info("=== Database initialized successfully ===")
    
    # Check the connection
    success, error_msg = check_connection()
    if success:
        logger.info("✅ Database connection check passed")
    else:
        logger.error(f"❌ Database connection check failed: {error_msg}")
        
    # Try to list tables
    logger.info("=== Trying to list database tables ===")
    from sqlalchemy import create_engine, text
    from app.core.config import get_database_url
    engine = create_engine(get_database_url())
    with engine.connect() as conn:
        result = conn.execute(text("SHOW TABLES"))
        tables = [row[0] for row in result]
        logger.info(f"✅ Found {len(tables)} tables in the database:")
        for table in tables:
            logger.info(f"  - {table}")
        
except Exception as e:
    logger.error(f"❌ Error initializing database: {e}")
    import traceback
    logger.error(traceback.format_exc())
