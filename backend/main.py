from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from database import engine, SessionLocal
from models import Base, Brand
from schemas import BrandCreate
from email_service import send_onboarding_email, email_domain_exists

from datetime import datetime
import re

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# 🔍 VALIDATION FUNCTIONS
# -----------------------------
def is_valid_email(email: str):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email)


def is_valid_name(name: str):
    return name.replace(" ", "").isalpha() and len(name) >= 3


def is_future_or_today(date_str: str):
    try:
        input_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        return input_date >= datetime.today().date()
    except:
        return False


# -----------------------------
# 🚀 MAIN API
# -----------------------------
@app.post("/submit")
def submit_brand(data: BrandCreate):
    db = SessionLocal()

    # 1. Duplicate check
    existing = db.query(Brand).filter(Brand.brand_name == data.brand_name).first()
    if existing:
        db.close()
        raise HTTPException(status_code=400, detail="Brand already exists")

    # 2. Email format
    if not is_valid_email(data.billing_email):
        db.close()
        raise HTTPException(status_code=400, detail="Invalid email format")

    # 3. Email domain
    if not email_domain_exists(data.billing_email):
        db.close()
        raise HTTPException(status_code=400, detail="Email domain invalid")

    # 4. Name validation
    if not is_valid_name(data.account_manager):
        db.close()
        raise HTTPException(status_code=400, detail="Invalid manager name")

    # 5. Date validation
    if not is_future_or_today(data.start_date):
        db.close()
        raise HTTPException(status_code=400, detail="Start date cannot be past")

    # -----------------------------
    # 💾 SAVE DATA
    # -----------------------------
    new_brand = Brand(
        brand_name=data.brand_name,
        account_manager=data.account_manager,
        category=data.category,
        start_date=data.start_date,
        deliverables=data.deliverables,
        billing_email=data.billing_email,
        invoice_cycle=data.invoice_cycle
    )

    db.add(new_brand)
    db.commit()

    # -----------------------------
    # 📧 SEND EMAIL
    # -----------------------------
    email_status = send_onboarding_email(
        brand_name=data.brand_name,
        manager_name=data.account_manager,
        client_email=data.billing_email
    )

    db.close()

    return {
        "status": "accepted",
        "email_status": email_status
    }


# -----------------------------
# 📊 READ API
# -----------------------------
@app.get("/brands")
def get_brands():
    db = SessionLocal()
    brands = db.query(Brand).all()
    db.close()
    return brands