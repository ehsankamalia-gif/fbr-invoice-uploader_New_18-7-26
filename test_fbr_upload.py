
import requests
import json
from datetime import datetime

# FBR Sandbox Credentials from the provided image
POST_URL = "https://gw.fbr.gov.pk/di_data/v1/di/postinvoicedata_sb"
VALIDATE_URL = "https://gw.fbr.gov.pk/di_data/v1/di/validateinvoicedata_sb"
TOKEN = "4321813f-3182-31b1-b6b5-021764789bc7"

def create_sample_invoice():
    """Create a sample invoice payload for FBR Sandbox"""
    return {
        "InvoiceNumber": f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "InvoiceRefNo": "",
        "ScenarioID": "SN001",
        "POSID": 966416,
        "USIN": "EHS",
        "DateTime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "BuyerNTN": "",
        "BuyerCNIC": "4220112345678",
        "BuyerName": "Test Buyer",
        "BuyerPhoneNumber": "03001234567",
        "BuyerProvince": "Punjab",
        "BuyerRegistrationType": "Unregistered",
        "SellerName": "Ehsan Trader",
        "SellerNTN": "",
        "SellerCNIC": "",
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
                "SROItemSerialNo": "",
                "InvoiceType": 1
            }
        ]
    }

def test_validate_invoice():
    """Test invoice validation first"""
    invoice = create_sample_invoice()
    
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("Validating invoice with FBR Sandbox...")
    print("Payload:", json.dumps(invoice, indent=2))
    
    try:
        response = requests.post(
            VALIDATE_URL,
            json=invoice,
            headers=headers,
            timeout=(10, 60),
            verify=False
        )
        
        print(f"\nValidate Response Status Code: {response.status_code}")
        print("Validate Response Body:", response.text)
        return response
    except requests.exceptions.RequestException as e:
        print(f"\nError validating invoice: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Validation Error Response Body: {e.response.text}")
        return None

def upload_invoice():
    """Upload invoice to FBR Sandbox"""
    invoice = create_sample_invoice()
    
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    
    print("\nUploading invoice to FBR Sandbox...")
    print("Payload:", json.dumps(invoice, indent=2))
    
    try:
        response = requests.post(
            POST_URL,
            json=invoice,
            headers=headers,
            timeout=(10, 60),
            verify=False
        )
        
        print(f"\nResponse Status Code: {response.status_code}")
        print("Response Body:", response.text)
        return response
    except requests.exceptions.RequestException as e:
        print(f"\nError uploading invoice: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Error Response Body: {e.response.text}")
        return None

if __name__ == "__main__":
    # First test validation
    validate_response = test_validate_invoice()
    print("\n" + "="*80)
    # Then try upload
    upload_response = upload_invoice()
