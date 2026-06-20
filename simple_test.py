
import requests
import json
from datetime import datetime

BASE_URL = "https://gw.fbr.gov.pk/di_data/v1/di/postinvoicedata_sb"
TOKEN = "4321813f-3182-31b1-b6b5-021764789bc7"


def create_sample_invoice():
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
        "SellerNTN": "",  # Try both, or one at a time
        "SellerCNIC": "1234567890123",  # Dummy 13-digit CNIC for testing
        "SellerProvince": "",
        "SellerAddress": "",
        "TotalBillAmount": 1180.0,
        "TotalQuantity": 1.0,
        "TotalSaleValue": 1000.0,
        "TotalTaxCharged": 180.0,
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
                "SaleValue": 1000.0,
                "TotalAmount": 1180.0,
                "TaxCharged": 180.0,
                "FurtherTax": 0.0,
                "ExtraTax": 0.0,
                "SROScheduleNo": "",
                "FEDPayable": 0.0,
                "SaleType": "Local",
                "TotalValues": 1000.0,
                "ValueSalesExcludingST": 1000.0,
                "FixedNotifiedValueOrRetailPrice": 0.0,
                "SalesTaxWithheldAtSource": 0.0,
                "SROItemSerialNo": ""
            }
        ]
    }


def main():
    print("📝 Creating sample invoice...")
    invoice = create_sample_invoice()
    print(json.dumps(invoice, indent=2))

    print("\n📤 Sending request to FBR sandbox...")
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            BASE_URL,
            json=invoice,
            headers=headers,
            timeout=(10, 60),
            verify=False
        )
        print(f"\n✅ Response Status Code: {response.status_code}")
        print(f"📄 Response Body: {response.text}")

        response.raise_for_status()
        print("\n🎉 Request successful!")
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Request failed: {e}")
        if hasattr(e, "response") and e.response is not None:
            print(f"📄 Error response: {e.response.text}")
        return None


if __name__ == "__main__":
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    main()
