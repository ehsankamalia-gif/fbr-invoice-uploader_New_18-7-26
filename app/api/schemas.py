from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime as dt

class InvoiceItemCreate(BaseModel):
    item_code: str
    item_name: str
    pct_code: Optional[str] = Field(default=None)
    hs_code: Optional[str] = Field(default=None)
    uom: Optional[str] = Field(default=None)
    total_values: float = 0.0
    value_sales_excluding_st: float = 0.0
    fixed_notified_value_or_retail_price: float = 0.0
    sales_tax_withheld_at_source: float = 0.0
    extra_tax: Optional[float] = Field(default=None)
    sro_schedule_no: Optional[str] = Field(default=None)
    fed_payable: float = 0.0
    sale_type: Optional[str] = Field(default=None)
    sro_item_serial_no: Optional[str] = Field(default=None)
    quantity: float
    tax_rate: float
    sale_value: float
    tax_charged: float # Explicitly passed
    further_tax: float = 0.0 # Added Further Tax
    discount: float = 0.0
    chassis_number: Optional[str] = Field(default=None)
    engine_number: Optional[str] = Field(default=None)
    model_name: Optional[str] = Field(default=None)
    color: Optional[str] = Field(default=None)

class InvoiceCreate(BaseModel):
    invoice_number: str
    datetime: dt = Field(default_factory=dt.utcnow)
    invoice_type: Optional[str] = Field(default=None)
    invoice_ref_no: Optional[str] = Field(default=None)
    scenario_id: Optional[str] = Field(default=None)
    seller_province: Optional[str] = Field(default=None)
    seller_address: Optional[str] = Field(default=None)
    buyer_name: Optional[str] = Field(default=None)
    buyer_father_name: Optional[str] = Field(default=None)
    buyer_ntn: Optional[str] = Field(default=None)
    buyer_cnic: Optional[str] = Field(default=None)
    buyer_phone: Optional[str] = Field(default=None)
    buyer_address: Optional[str] = Field(default=None)
    buyer_province: Optional[str] = Field(default=None)
    buyer_registration_type: Optional[str] = Field(default=None)
    buyer_type: Optional[str] = Field(default="INDIVIDUAL") # Added for dealer support
    payment_mode: str = "Cash"
    discount: float = 0.0
    items: List[InvoiceItemCreate]

class InvoiceResponse(InvoiceCreate):
    id: int
    pos_id: str
    usin: str
    total_sale_value: float
    total_tax_charged: float
    total_further_tax: float = 0.0
    total_quantity: float
    total_amount: float
    fbr_invoice_number: Optional[str] = None
    is_fiscalized: bool
    sync_status: str

    model_config = {
        "from_attributes": True
    }

class PriceBase(BaseModel):
    model: str
    base_price: float
    tax_amount: float
    levy_amount: float
    total_price: float
    optional_features: Optional[dict] = None
    currency: str = "Rs"

class PriceCreate(PriceBase):
    pass

class PriceResponse(PriceBase):
    id: int
    effective_date: dt
    expiration_date: Optional[dt] = None

    model_config = {
        "from_attributes": True
    }
