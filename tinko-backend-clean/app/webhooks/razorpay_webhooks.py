from fastapi import APIRouter, Request, HTTPException, Header, Depends
from sqlalchemy.orm import Session
import hmac
import hashlib
import json

from app.db import get_db
from app.models import PspEvent, MerchantCredentials, Transaction

router = APIRouter(prefix="/v1/webhooks/razorpay", tags=["webhooks"])

@router.post("")
async def razorpay_webhook(
    request: Request,
    x_razorpay_signature: str = Header(None),
    db: Session = Depends(get_db)
):
    if not x_razorpay_signature:
        raise HTTPException(status_code=400, detail="Missing signature")

    body_bytes = await request.body()
    payload = await request.json()
    
    # In a real multi-tenant system, you need to know WHICH merchant this is for.
    # Razorpay webhooks don't send the merchant ID in the header.
    # You typically use a unique URL per merchant: /v1/webhooks/razorpay/{merchant_id}
    # OR you look up the order_id/payment_id in your DB to find the merchant.
    
    # For this implementation, we'll assume we can find the merchant via the entity ID in the payload.
    # This is complex. For simplicity in this "Manual Connect" module, we will assume
    # the user has configured the webhook secret in the dashboard and we might need to iterate
    # or use a specific strategy. 
    
    # STRATEGY: Try to find the transaction first if it exists.
    # If it's a payment.failed, we might have the order_id.
    
    event_type = payload.get('event')
    entity = payload.get('payload', {}).get('payment', {}).get('entity', {})
    order_id = entity.get('order_id')
    
    merchant_id = None
    webhook_secret = None
    
    if order_id:
        txn = db.query(Transaction).filter(Transaction.razorpay_order_id == order_id).first()
        if txn:
            merchant_id = txn.org_id
            
    if not merchant_id:
        # Fallback: If we can't find by order, we can't verify signature easily without trying ALL secrets.
        # This is a known limitation of single-endpoint multi-tenant webhooks without unique URLs.
        # For now, we'll log it and return 200 to avoid retries if we can't process.
        print("Could not identify merchant for webhook.")
        return {"status": "ignored_no_merchant"}

    # Fetch secret
    creds = db.query(MerchantCredentials).filter(
        MerchantCredentials.merchant_id == merchant_id,
        MerchantCredentials.gateway == "razorpay"
    ).first()
    
    if not creds or not creds.webhook_secret:
        print(f"No webhook secret for merchant {merchant_id}")
        return {"status": "ignored_no_secret"}
        
    webhook_secret = creds.webhook_secret

    # Verify Signature
    msg = body_bytes.decode('utf-8')
    expected_signature = hmac.new(
        key=webhook_secret.encode(),
        msg=msg.encode(),
        digestmod=hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, x_razorpay_signature):
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Log Event
    event_id = payload.get('id')
    existing_event = db.query(PspEvent).filter(PspEvent.psp_event_id == event_id).first()
    if not existing_event:
        new_event = PspEvent(
            provider="razorpay",
            event_type=event_type,
            psp_event_id=event_id,
            payload=payload
        )
        db.add(new_event)
        db.commit()

    # Process Logic (Simplified)
    if event_type == "payment.failed":
        # Trigger Recovery Logic Here
        pass
    elif event_type == "payment.captured":
        # Mark transaction as success
        if order_id:
            txn = db.query(Transaction).filter(Transaction.razorpay_order_id == order_id).first()
            if txn:
                txn.razorpay_payment_id = entity.get('id')
                # txn.status = "success" # Assuming status field exists or mapped
                db.commit()

    return {"status": "ok"}
