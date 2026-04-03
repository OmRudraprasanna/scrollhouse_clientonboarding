from sqlalchemy import Column, Integer, String
from database import Base

class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    brand_name = Column(String)
    account_manager = Column(String)
    category = Column(String)
    start_date = Column(String)
    deliverables = Column(Integer)
    billing_email = Column(String)
    invoice_cycle = Column(String)