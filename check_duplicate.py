
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.db.session import SessionLocal, init_db
from app.db.models import Customer, CustomerType

init_db()
db = SessionLocal()

try:
    dealer_212 = db.query(Customer).filter(Customer.id == 212).first()
    dealer_467 = db.query(Customer).filter(Customer.id == 467).first()
    
    print("Dealer 212:")
    print(f"  ID: {dealer_212.id}")
    print(f"  Business Name: {dealer_212.business_name}")
    print(f"  Normalized: {dealer_212.normalized_business_name}")
    print(f"  Name: {dealer_212.name}")
    print(f"  CNIC: {dealer_212.cnic}")
    print()
    print("Dealer 467:")
    print(f"  ID: {dealer_467.id}")
    print(f"  Business Name: {dealer_467.business_name}")
    print(f"  Normalized: {dealer_467.normalized_business_name}")
    print(f"  Name: {dealer_467.name}")
    print(f"  CNIC: {dealer_467.cnic}")
    
finally:
    db.close()
