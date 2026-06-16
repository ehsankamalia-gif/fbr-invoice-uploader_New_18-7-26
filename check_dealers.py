
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.db.session import SessionLocal, init_db
from app.db.models import Customer, CustomerType
from app.utils.string_utils import normalize_business_name

def main():
    # Initialize the database first
    init_db()

    db = SessionLocal()
    try:
        print("=" * 80)
        print("Checking Dealers")
        print("=" * 80)
        
        dealers = db.query(Customer).filter(Customer.type == CustomerType.DEALER.value).all()
        print(f"Found {len(dealers)} dealers:\n")
        
        dealers_without_business = []
        
        for d in dealers:
            print(f"ID: {d.id}")
            print(f"  Business Name: '{d.business_name}' (type: {type(d.business_name)})")
            print(f"  Normalized Business Name: '{d.normalized_business_name}'")
            print(f"  Name: '{d.name}'")
            print(f"  CNIC: '{d.cnic}'")
            print(f"  Phone: '{d.phone}'")
            print(f"  Address: '{d.address}'")
            print(f"  NTN: '{d.ntn}'")
            print(f"  Type: '{d.type}'")
            print("-" * 40)
            
            if not d.business_name or not d.business_name.strip():
                dealers_without_business.append(d)
        
        if dealers_without_business:
            print("\n" + "=" * 80)
            print(f"Found {len(dealers_without_business)} dealers missing business name!")
            print("=" * 80)
            
            for d in dealers_without_business:
                print(f"\nID: {d.id}")
                print(f"  Name: '{d.name}'")
                print(f"  CNIC: '{d.cnic}'")
                
                # Try to set business name as name (upper case) if not set
                if d.name:
                    suggested_name = d.name.strip().upper()
                    print(f"  Suggested Business Name: '{suggested_name}'")
                    
                    # Check for duplicates
                    norm_suggested = normalize_business_name(suggested_name)
                    existing = db.query(Customer).filter(
                        Customer.normalized_business_name == norm_suggested,
                        Customer.id != d.id
                    ).first()
                    
                    if not existing:
                        print(f"  Setting business name to '{suggested_name}'...")
                        d.business_name = suggested_name
                        d.normalized_business_name = norm_suggested
                    else:
                        # Try to make it unique by adding a number
                        counter = 1
                        unique_found = False
                        while not unique_found and counter < 100:
                            unique_suggested = f"{suggested_name} {counter}"
                            unique_norm = normalize_business_name(unique_suggested)
                            existing_unique = db.query(Customer).filter(
                                Customer.normalized_business_name == unique_norm,
                                Customer.id != d.id
                            ).first()
                            
                            if not existing_unique:
                                print(f"  WARNING: Original name taken. Setting to '{unique_suggested}'...")
                                d.business_name = unique_suggested
                                d.normalized_business_name = unique_norm
                                unique_found = True
                            else:
                                counter += 1
                        
                        if not unique_found:
                            print(f"  WARNING: Could not find unique business name for dealer ID {d.id}!")
                else:
                    print("  WARNING: Dealer has no name either - cannot auto-fix!")
        
        # Also check dealers with business name but missing normalized_business_name
        print("\n" + "=" * 80)
        print("Checking dealers with missing normalized_business_name...")
        print("=" * 80)
        dealers_missing_norm = [d for d in dealers if d.business_name and not d.normalized_business_name]
        
        for d in dealers_missing_norm:
            print(f"ID: {d.id} - Business Name: '{d.business_name}'")
            norm_name = normalize_business_name(d.business_name)
            
            # Check if normalized name already exists
            existing = db.query(Customer).filter(
                Customer.normalized_business_name == norm_name,
                Customer.id != d.id
            ).first()
            
            if not existing:
                print("  Setting normalized_business_name...")
                d.normalized_business_name = norm_name
            else:
                print(f"  WARNING: Normalized name '{norm_name}' already exists for dealer ID {existing.id}. Skipping.")
        
        # Commit changes automatically
        if dealers_without_business or dealers_missing_norm:
            print("\nAutomatically saving changes...")
            db.commit()
            print("Changes saved successfully!")
        else:
            print("\nAll dealers have valid business and normalized business names!")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()

