
import requests
import json
from datetime import datetime

# FBR Sandbox Credentials from the provided image
BASE_URL = "https://gw.fbr.gov.pk/di_data/v1/di/postinvoicedata_sb"
TOKEN = "4321813f-3182-31b1-b6b5-021764789bc7"

def create_sample_invoice():
    """Create a sample invoice payload for FBR Sandbox"""
    return {
        "InvoiceNumber": f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "InvoiceRefNo": "",
        "ScenarioID": "SN001",
        "POSID": 1,
        "USIN": "",
        "DateTime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "BuyerNTN": "",
        "BuyerCNIC": "4220112345678",
        "BuyerName": "Test Buyer",
        "BuyerPhoneNumber": "03001234567",
        "BuyerProvince": "Punjab",
        "BuyerRegistrationType": "Unregistered",
        "SellerProvince": "Punjab",
        "SellerAddress": "123 Test Street, Lahore",
        "TotalBillAmount": 1180.00,
        "TotalQuantity": 1.0,
        "TotalSaleValue": 1000.00,
        "TotalTaxCharged": 180.00,
        "TotalFurtherTax": 0.0,
        "TotalExtraTax": 0.0,
        "TotalFEDPayable": 0.0,
        "PaymentMode": 1,
        "InvoiceType": 1,
        "Items": [
            {
                "ItemCode": "ITEM001",
                "ItemName": "Test Item",
                "Quantity": 1.0,
                "PCTCode": "11001010",
                "HSCode": "",
                "UOM": "NOS",
                "TaxRate": 18.0,
                "SaleValue": 1000.00,
                "TotalAmount": 1180.00,
                "TaxCharged": 180.00,
                "FurtherTax": 0.0,
                "ExtraTax": 0.0,
                "SROScheduleNo": "",
                "FEDPayable": 0.0,
                "SaleType": "Local",
                "TotalValues": 1000.00,
                "ValueSalesExcludingST": 1000.00,
                "FixedNotifiedValueOrRetailPrice": 0.0,
                "SalesTaxWithheldAtSource": 0.0,
                "SROItemSerialNo": ""
            }
        ]
    }

def upload_invoice():
    """Upload invoice to FBR Sandbox"""
    invoice = create_sample_invoice()
    
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("Uploading invoice to FBR Sandbox...")
    print("Payload:", json.dumps(invoice, indent=2))
    
    try:
        response = requests.post(
            BASE_URL,
            json=invoice,
            headers=headers,
            timeout=(10, 60),
            verify=False  # Note: Sandbox might have valid certs, but just in case
        )
        
        print(f"\nResponse Status Code: {response.status_code}")
        print("Response Body:", response.text)
        
        response.raise_for_status()
        print("\n✅ Invoice uploaded successfully!")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error uploading invoice: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Error Response Body: {e.response.text}")
        return None

if __name__ == "__main__":
    upload_invoice()
