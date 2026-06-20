
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from app.core.bootstrap import run_bootstrap
from app.db.session import init_db
from app.services.settings_service import settings_service
from app.api.fbr_client import fbr_client
from datetime import datetime

def main():
    print("🚀 Starting bootstrap process...")
    if not run_bootstrap():
        print("❌ Bootstrap failed")
        return
    
    print("\n✅ Bootstrap successful!")
    
    print("\n🔧 Initializing database...")
    init_db()
    print("✅ Database initialized!")
    
    # Update the sandbox settings
    print("\n📝 Updating sandbox configuration...")
    try:
        settings_service.save_environment(
            env="SANDBOX",
            base_url="https://gw.fbr.gov.pk/di_data/v1/di/postinvoicedata_sb",
            pos_id="",
            usin="",
            token="4321813f-3182-31b1-b6b5-021764789bc7",
            secret_key="",
            tax_rate="18.0",
            pct_code="8711.2010",
            invoice_type="Standard",
            discount="0.0",
            item_code="",
            item_name="",
            business_name="Ehsan Trader",
            seller_province="",
            seller_address=""
        )
        print("✅ Sandbox configuration saved successfully!")
        
        # Set sandbox as active
        print("\n🔄 Setting SANDBOX as active environment...")
        settings_service.set_active_environment("SANDBOX")
        print("✅ Active environment set to SANDBOX!")
        
    except Exception as e:
        print(f"❌ Failed to save sandbox configuration: {e}")
        return
    
    # Verify settings
    print("\n📋 Current active settings:")
    active_settings = settings_service.get_active_settings()
    for key, value in active_settings.items():
        if key in ["token", "secret_key"]:
            masked = f"****{value[-4:]}" if len(value) > 4 else "****"
            print(f"  {key}: {masked}")
        else:
            print(f"  {key}: {value}")
    
    # Test invoice upload
    print("\n📤 Testing invoice upload...")
    try:
        invoice_data = {
            "invoice_number": f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "invoice_type": "Tax Invoice",
            "invoice_ref_no": "",
            "scenario_id": "SN001",
            "seller_province": "",
            "seller_address": "",
            "buyer_name": "Test Buyer",
            "buyer_cnic": "4220112345678",
            "buyer_ntn": "",
            "buyer_phone": "03001234567",
            "buyer_address": "Test Address",
            "buyer_province": "Punjab",
            "buyer_registration_type": "Unregistered",
            "payment_mode": "Cash",
            "discount": 0.0,
            "total_sale_value": 1000.0,
            "total_tax_charged": 180.0,
            "total_further_tax": 0.0,
            "total_quantity": 1.0,
            "total_amount": 1180.0,
            "items": [
                {
                    "item_code": "ITEM001",
                    "item_name": "Test Item",
                    "pct_code": "11001010",
                    "hs_code": "",
                    "uom": "NOS",
                    "quantity": 1.0,
                    "tax_rate": 18.0,
                    "sale_value": 1000.0,
                    "total_amount": 1180.0,
                    "tax_charged": 180.0,
                    "further_tax": 0.0,
                    "discount": 0.0,
                    "total_values": 1000.0,
                    "value_sales_excluding_st": 1000.0,
                    "fixed_notified_value_or_retail_price": 0.0,
                    "sales_tax_withheld_at_source": 0.0,
                    "extra_tax": 0.0,
                    "sro_schedule_no": "",
                    "fed_payable": 0.0,
                    "sale_type": "Local",
                    "sro_item_serial_no": ""
                }
            ]
        }
        
        result = fbr_client.post_invoice(invoice_data)
        print("\n✅ Invoice uploaded successfully!")
        print("Response:")
        print(result)
        
    except Exception as e:
        print(f"\n❌ Invoice upload failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
