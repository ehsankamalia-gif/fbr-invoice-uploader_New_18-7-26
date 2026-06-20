
from app.services.settings_service import settings_service

# Update sandbox environment with provided credentials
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

# Set sandbox as active environment
settings_service.set_active_environment("SANDBOX")

# Verify the settings are correct
print("✅ Updated sandbox settings successfully!")
print("\nCurrent active environment:", settings_service.get_active_environment())
print("\nActive settings:")
for key, value in settings_service.get_active_settings().items():
    if key == "token":
        value = f"****{value[-4:]}" if len(value) > 4 else "****"
    print(f"  {key}: {value}")
