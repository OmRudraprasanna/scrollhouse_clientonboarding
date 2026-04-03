from pydantic import BaseModel

class BrandCreate(BaseModel):
    brand_name: str
    account_manager: str
    category: str
    start_date: str
    deliverables: int
    billing_email: str
    invoice_cycle: str