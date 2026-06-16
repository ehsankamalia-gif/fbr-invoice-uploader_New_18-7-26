
import os
import urllib.parse
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

def test_database_connection():
    print("Testing database connection...")
    
    # Get database config
    server = os.getenv("DB_SERVER", "localhost")
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "fbr_invoice_uploader")
    
    print(f"Server: {server}")
    print(f"User: {user}")
    print(f"Port: {port}")
    print(f"Database: {name}")
    
    try:
        # Try pymysql first
        import pymysql
        print("\nTesting pymysql connection...")
        conn = pymysql.connect(
            host=server,
            user=user,
            password=password,
            port=int(port),
            database=name,
            connect_timeout=5
        )
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✅ Connected successfully! MySQL version: {version[0]}")
        cursor.close()
        conn.close()
        
        # Now test the app's get_database_url function
        print("\nTesting app's get_database_url...")
        from app.core.config import get_database_url
        db_url = get_database_url()
        print(f"Database URL: {db_url}")
        
        # Test SQLAlchemy engine
        from sqlalchemy import create_engine, text
        print("\nTesting SQLAlchemy connection...")
        engine = create_engine(db_url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print(f"✅ SQLAlchemy test query executed successfully: {result.fetchone()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Database connection error: {type(e).__name__}: {e}")
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_database_connection()
