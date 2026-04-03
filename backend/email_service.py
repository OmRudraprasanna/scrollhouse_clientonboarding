import os
import smtplib
import dns.resolver

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv("config/secrets.env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")


# -----------------------------
# 🔍 EMAIL DOMAIN CHECK
# -----------------------------
def email_domain_exists(email: str):
    try:
        domain = email.split("@")[1]
        records = dns.resolver.resolve(domain, "MX")
        return len(records) > 0
    except:
        return False


# -----------------------------
# 🤖 GET LLM (lazy load)
# -----------------------------
def get_llm():
    if not GEMINI_API_KEY:
        raise ValueError("Missing GEMINI_API_KEY")

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GEMINI_API_KEY
    )


# -----------------------------
# 📧 SEND EMAIL FUNCTION
# -----------------------------
def send_onboarding_email(brand_name, manager_name, client_email):

    # 🔥 Generate Email
    llm = get_llm()

    prompt = f"""
Write a professional welcome email.

Brand: {brand_name}
Manager: {manager_name}

Keep it short and business-friendly.
"""

    response = llm.invoke(prompt)

    subject = f"Welcome to Scrollhouse, {brand_name}"
    body = response.content

    # 🔥 Send Email
    msg = MIMEMultipart()
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = client_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain", "utf-8"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_ADDRESS, client_email, msg.as_string())

        return "Email sent"

    except Exception as e:
        return f"Failed: {str(e)}"