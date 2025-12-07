from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
import secrets

from app.deps import get_db, get_current_user
from app.models import User, Transaction, RecoveryAttempt
from app.config.razorpay_client import get_razorpay_client
from app.services.email_service import send_email
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/v1/recoveries", tags=["recoveries"])

class TestLinkRequest(BaseModel):
    email: str
    gateway: str

@router.post("/test-magic-link")
async def send_test_magic_link(
    req: TestLinkRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generates a dummy failed payment and sends a recovery link.
    """
    try:
        if not current_user.org_id:
            raise HTTPException(status_code=400, detail="User not in organization")

        # 1. Create a dummy failed transaction
        txn = Transaction(
            transaction_ref=f"test_{secrets.token_hex(8)}",
            amount=10000, # 100.00
            currency="INR",
            org_id=current_user.org_id,
            description="Test Transaction for Recovery",
            customer_email=req.email
        )
        db.add(txn)
        db.flush() # Get ID

        # 2. Generate Recovery Link
        token = secrets.token_urlsafe(32)
        recovery = RecoveryAttempt(
            transaction_id=txn.id,
            transaction_ref=txn.transaction_ref,
            channel="email",
            token=token,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            status="created"
        )
        db.add(recovery)
        db.commit()

        # 3. Construct URL (In production, use env var for frontend base)
        # For now, assuming localhost or configured domain
        recovery_url = f"https://tinko.in/pay/{token}"
        
        # 4. Send Email (Real)
        email_subject = "Action Required: Complete your payment"
        email_text = f"Your payment failed. Click here to retry: {recovery_url}"
        email_html = f"""
        <div style="font-family: sans-serif; padding: 20px; text-align: center;">
            <h2 style="color: #d9534f;">Payment Failed</h2>
            <p>We noticed your recent transaction didn't go through.</p>
            <p>Don't worry, we've saved your cart. Click below to complete your purchase securely:</p>
            <a href="{recovery_url}" style="display: inline-block; padding: 12px 24px; background-color: #0044CC; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">Complete Payment</a>
            <p style="margin-top: 20px; font-size: 12px; color: #777;">Link expires in 24 hours.</p>
        </div>
        """
        
        try:
            await send_email(
                to_email=req.email,
                subject=email_subject,
                text=email_text,
                html=email_html,
                background=True 
            )
        except Exception as e:
            # Log the error and return a 500 so the frontend knows something went wrong
            print(f"❌ Failed to send email: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Global Error: {str(e)}")

def create_retry_order(transaction_id: int, db: Session):
    """
    Creates a new Razorpay order for a failed transaction to be used in the recovery page.
    """
    txn = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not txn:
        raise ValueError("Transaction not found")
        
    client = get_razorpay_client(txn.org_id, db)
    
    order_data = {
        "amount": txn.amount,
        "currency": txn.currency,
        "receipt": f"retry_{txn.transaction_ref}",
        "notes": {"original_txn_id": txn.id, "type": "recovery"}
    }
    
    order = client.order.create(data=order_data)
    return order

@router.get("/verify/{token}")
def verify_recovery_token(
    token: str,
    db: Session = Depends(get_db)
):
    """
    Validates token and prepares the payment session.
    """
    recovery = db.query(RecoveryAttempt).filter(RecoveryAttempt.token == token).first()
    
    if not recovery:
        raise HTTPException(status_code=404, detail="Invalid recovery link")
        
    if recovery.status == "used":
        raise HTTPException(status_code=400, detail="Payment link already used")
        
    if recovery.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Payment link expired")

    txn = db.query(Transaction).filter(Transaction.id == recovery.transaction_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Get Merchant Public Key
    creds = db.query(MerchantCredentials).filter(
        MerchantCredentials.merchant_id == txn.org_id,
        MerchantCredentials.gateway == "razorpay"
    ).first()
    
    if not creds:
        raise HTTPException(status_code=500, detail="Merchant gateway configuration missing")

    # Create Fresh Order
    try:
        order = create_retry_order(txn.id, db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create payment order: {str(e)}")

    # Update recovery record with opened status if not already
    if recovery.status == "created" or recovery.status == "sent":
        recovery.status = "opened"
        recovery.opened_at = datetime.now(timezone.utc)
        db.commit()

    return {
        "valid": True,
        "key_id": creds.key_id,
        "order_id": order['id'],
        "amount": order['amount'],
        "currency": order['currency'],
        "merchant_name": "Tinko Merchant", # Should fetch from Org table
        "description": txn.description,
        "customer_email": txn.customer_email,
        "customer_phone": txn.customer_phone
    }

