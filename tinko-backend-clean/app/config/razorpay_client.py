import razorpay
from sqlalchemy.orm import Session
from cryptography.fernet import Fernet
import os

from app.models import MerchantCredentials
from app.db import SessionLocal

# Ensure we use the same key as onboarding
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())
cipher_suite = Fernet(ENCRYPTION_KEY.encode())

def get_razorpay_client(merchant_id: int, db: Session = None):
    """
    Retrieves and decrypts credentials for a merchant and returns a Razorpay client.
    """
    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True

    try:
        creds = db.query(MerchantCredentials).filter(
            MerchantCredentials.merchant_id == merchant_id,
            MerchantCredentials.gateway == "razorpay"
        ).first()

        if not creds:
            raise ValueError(f"No Razorpay credentials found for merchant {merchant_id}")

        # Decrypt secret
        key_secret = cipher_suite.decrypt(creds.key_secret_encrypted.encode()).decode()

        return razorpay.Client(auth=(creds.key_id, key_secret))
    finally:
        if close_db:
            db.close()
