# app/routers/connectors_shopify.py
"""
Shopify Connector for Tinko.
Receives 'orders/cancelled' webhooks from Shopify and triggers recovery.
"""

from fastapi import APIRouter, Header, HTTPException, Request, Depends
from sqlalchemy.orm import Session
from typing import Optional
import hmac
import hashlib
import base64
import json

from app.db import get_db
from app.models import Organization, Transaction, RecoveryAttempt, FailureEvent
from app.services.sms_service import send_recovery_sms
from app.services.email_service import send_email

router = APIRouter(tags=["Connectors - Shopify"])

# TODO: Start moving sensitive secrets to .env or Org credentials
# For MVP, we assume the user puts their Shopify Secret in Org.gateway_credentials or similar

def verify_shopify_webhook(data: bytes, hmac_header: str, secret: str) -> bool:
    digest = hmac.new(secret.encode('utf-8'), data, hashlib.sha256).digest()
    computed_hmac = base64.b64encode(digest)
    return hmac.compare_digest(computed_hmac, hmac_header.encode('utf-8'))

@router.post("/shopify/webhooks/{org_slug}/orders/cancelled")
async def shopify_order_cancelled(
    org_slug: str,
    request: Request,
    x_shopify_topic: str = Header(None),
    x_shopify_hmac_sha256: str = Header(None),
    x_shopify_shop_domain: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Webhook endpoint for Shopify 'orders/cancelled' event.
    Path: /v1/connectors/shopify/webhooks/{org_slug}/orders/cancelled
    """
    if x_shopify_topic != "orders/cancelled":
         # We only care about cancellations for recovery (or maybe failures if Shopify sends them)
         return {"message": "Ignored topic"}

    # 1. Fetch Organization
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    # 2. Get Secret (Assuming it's stored in gateway_credentials for now for 'shopify')
    # Structure: { "shopify": { "webhook_secret": "..." } }
    creds = org.gateway_credentials or {}
    shopify_creds = creds.get("shopify", {})
    secret = shopify_creds.get("webhook_secret")
    
    body_bytes = await request.body()

    # 3. Verify HMAC (Security)
    if secret:
         if not x_shopify_hmac_sha256:
              raise HTTPException(status_code=401, detail="Missing HMAC header")
         if not verify_shopify_webhook(body_bytes, x_shopify_hmac_sha256, secret):
              raise HTTPException(status_code=401, detail="Invalid HMAC signature")
    else:
        # Warn if running in insecure mode (Demo/MVP)
        print(f"⚠️ Warning: processing Shopify webhook for {org_slug} without secret verification.")

    payload = json.loads(body_bytes)

    # 4. Extract Data
    # Shopify payload: https://shopify.dev/docs/api/admin-rest/2023-10/resources/webhook#event-topics-orders-cancelled
    order_id = str(payload.get("id"))
    email = payload.get("email")
    phone = payload.get("phone") or payload.get("customer", {}).get("phone")
    
    # Amount is string in Shopify
    amount_str = payload.get("total_price", "0.00")
    currency = payload.get("currency", "INR")
    
    try:
        amount_cents = int(float(amount_str) * 100)
    except:
        amount_cents = 0

    # 5. Create Tinko Transaction
    # Check deduplication
    existing = db.query(Transaction).filter(
        Transaction.org_id == org.id,
        Transaction.transaction_ref == f"shopify-{order_id}"
    ).first()

    if existing:
        return {"message": "Transaction already processed"}

    new_txn = Transaction(
        org_id=org.id,
        transaction_ref=f"shopify-{order_id}",
        amount=amount_cents,
        currency=currency,
        customer_email=email,
        customer_phone=phone,
        description=f"Recovery for Order #{payload.get('order_number')}",
        # We could try to extract product image from line_items[0]
    )
    
    # Try to find an image
    if payload.get("line_items"):
        # Shopify doesn't always send image URL in line items webhook, might need product API loop
        # For now, leave empty or use fallback
        pass

    db.add(new_txn)
    db.commit()
    db.refresh(new_txn)

    # 6. Trigger Recovery (Immediate)
    # Note: We need to create a RecoveryAttempt first before scheduling.
    # The 'schedule_retry' task expects an attempt_id.
    
    # Create initial Attempt
    from app.models import RecoveryAttempt
    from datetime import datetime, timedelta, timezone
    from secrets import token_urlsafe
    
    token = token_urlsafe(16)
    attempt = RecoveryAttempt(
        transaction_id=new_txn.id,
        channel="email" if email else "sms", # Default channel logic
        token=token,
        status="created",
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    
    from app.tasks.retry_tasks import schedule_retry
    schedule_retry(attempt.id, org.id, delay_minutes=0)

    return {"status": "success", "tinko_id": new_txn.id}
