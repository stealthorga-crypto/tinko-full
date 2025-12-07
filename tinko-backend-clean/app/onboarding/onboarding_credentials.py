from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from cryptography.fernet import Fernet
import os

from app.deps import get_db, get_current_user
from app.models import MerchantCredentials, User
from app.config.settings import settings

router = APIRouter(prefix="/v1/onboarding/razorpay", tags=["onboarding"])

# Ensure we have a valid encryption key
# In production, this should be loaded from env (settings.ENCRYPTION_KEY)
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())
cipher_suite = Fernet(ENCRYPTION_KEY.encode())

class RazorpayCredentialsRequest(BaseModel):
    key_id: str
    key_secret: str
    webhook_secret: str = None

@router.post("/save")
def save_razorpay_credentials(
    creds: RazorpayCredentialsRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Saves encrypted Razorpay credentials for the merchant.
    """
    if not current_user.org_id:
        raise HTTPException(status_code=400, detail="User does not belong to an organization")

    # Encrypt the key_secret
    encrypted_secret = cipher_suite.encrypt(creds.key_secret.encode()).decode()

    # Check if credentials already exist
    existing_creds = db.query(MerchantCredentials).filter(
        MerchantCredentials.merchant_id == current_user.org_id,
        MerchantCredentials.gateway == "razorpay"
    ).first()

    if existing_creds:
        existing_creds.key_id = creds.key_id
        existing_creds.key_secret_encrypted = encrypted_secret
        existing_creds.webhook_secret = creds.webhook_secret
    else:
        new_creds = MerchantCredentials(
            merchant_id=current_user.org_id,
            gateway="razorpay",
            key_id=creds.key_id,
            key_secret_encrypted=encrypted_secret,
            webhook_secret=creds.webhook_secret
        )
        db.add(new_creds)

    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return {"status": "success", "next_step": "verify"}
