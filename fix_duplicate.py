
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.db.session import SessionLocal, init_db
from app.db.models import Customer
from app.utils.string_utils import normalize_business_name

init_db()
db = SessionLocal()

try:
    dealer_467 = db.query(Customer).filter(Customer.id == 467).first()
    
    if dealer_467:
        print(f"Current business name for 467: {dealer_467.business_name}")
        new_name = "CH CORPORATION 2"
        dealer_467.business_name = new_name
        dealer_467.normalized_business_name = normalize_business_name(new_name)
        print(f"Renamed to: {new_name}")
        db.commit()
        print("Saved successfully!")
    else:
        print("Dealer 467 not found!")
        
finally:
    db.close()
