"""
Razorpay Webhook Handler (Clean Production Version)
Handles:
- payment.captured
- order.paid
- payment.failed
- Idempotency via PspEvent table
- Maps events to Transaction
- Updates RecoveryAttempt
- Creates new attempts on failure
- Test mode + Live mode compatible
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_db
from app.models import PspEvent, Transaction
from app import models
from app.services.payments.razorpay_adapter import RazorpayAdapter
from app.analytics.sink import emit


# -------------------------------------------------------
# IMPORTANT: Router MUST be declared BEFORE any endpoints
# -------------------------------------------------------
router = APIRouter(tags=["Razorpay Webhooks"])


# -------------------------------------------------------
#                  MAIN WEBHOOK HANDLER
# -------------------------------------------------------
@router.post("", include_in_schema=True)
async def webhook_razorpay(request: Request, db: Session = Depends(get_db)):
    # -------------------------------------------------------
    # STEP 1 — READ RAW BODY
    # -------------------------------------------------------
    body = await request.body()

    # Try load JSON
    try:
        raw_payload = json.loads(body)
    except:
        raw_payload = {"raw": str(body)}

    # Normalize test-mode list payload
    if isinstance(raw_payload, list):
        raw_payload = raw_payload[0]

    # -------------------------------------------------------
    # STEP 2 — Validate Razorpay Signature
    # -------------------------------------------------------
    signature = request.headers.get("X-Razorpay-Signature")
    if not signature:
        return {"status": "error", "message": "Missing signature"}

    try:
        adapter = RazorpayAdapter()
        event = adapter.validate_webhook(body, signature)
    except Exception as e:
        return {"status": "error", "message": f"Invalid signature: {e}"}

    event_type = event.get("event")
    payload = event.get("payload", {})

    # Normalize payload in case test mode sends list
    if isinstance(payload, list):
        payload = payload[0]

    # -------------------------------------------------------
    # STEP 3 — Extract order_id / payment_id
    # -------------------------------------------------------
    payment_id: Optional[str] = None
    order_id: Optional[str] = None

    if "payment" in payload:
        entity = payload["payment"]["entity"]
        payment_id = entity.get("id")
        order_id = entity.get("order_id")

    elif "order" in payload:
        entity = payload["order"]["entity"]
        order_id = entity.get("id")

    if not event_type:
        return {"status": "ok", "message": "ignored_no_event"}

    uid = f"razorpay:{event_type}:{payment_id or order_id}"
    if uid is None:
        return {"status": "ok", "message": "ignored_no_uid"}

    # -------------------------------------------------------
    # STEP 4 — IDEMPOTENCY CHECK
    # -------------------------------------------------------
    existing = (
        db.query(PspEvent)
        .filter(PspEvent.psp_event_id == uid)
        .first()
    )

    if existing:
        return {"status": "ok", "idempotent": True}

    # Record new PSP event
    psp = PspEvent(
        provider="razorpay",
        event_type=event_type,
        psp_event_id=uid,
        payload=event
    )
    db.add(psp)
    db.flush()

    # -------------------------------------------------------
    # STEP 5 — Fetch Related Transaction (order_id or receipt)
    # -------------------------------------------------------
    txn = None

    if order_id:
        txn = (
            db.query(Transaction)
            .filter(Transaction.razorpay_order_id == order_id)
            .first()
        )

    # Fallback via receipt
    if not txn:
        receipt = (
            payload.get("order", {}).get("entity", {}).get("receipt")
            or payload.get("payment", {}).get("entity", {}).get("notes", {}).get("receipt")
        )
        if receipt:
            txn = (
                db.query(Transaction)
                .filter(Transaction.transaction_ref == receipt)
                .first()
            )

    if not txn:
        return {"status": "ok", "message": "txn_not_found"}

    # -------------------------------------------------------
    # STEP 6 — Handle Success Event (payment captured)
    # -------------------------------------------------------
    if event_type in ("payment.captured", "order.paid"):
        txn.razorpay_payment_id = payment_id or txn.razorpay_payment_id

        # Close the latest open recovery attempt
        attempt = (
            db.query(models.RecoveryAttempt)
            .filter(
                (models.RecoveryAttempt.transaction_id == txn.id)
                | (models.RecoveryAttempt.transaction_ref == txn.transaction_ref)
            )
            .order_by(models.RecoveryAttempt.id.desc())
            .first()
        )

        if attempt and attempt.status != "completed":
            attempt.status = "completed"
            attempt.used_at = datetime.utcnow()

        db.commit()

        # Emit analytics
        try:
            emit("payment_result", {
                "provider": "razorpay",
                "order_id": order_id,
                "payment_id": payment_id,
                "transaction_ref": txn.transaction_ref,
                "org_id": txn.org_id,
                "status": "success",
            })
        except:
            pass

        return {"status": "ok", "captured": True}

    # -------------------------------------------------------
    # STEP 7 — Handle Failure Event (payment failed)
    # -------------------------------------------------------
    if event_type == "payment.failed":
        payment = payload.get("payment", {}).get("entity", {})
        error_code = payment.get("error_code")
        error_desc = payment.get("error_description")

        # Log Failure Event
        fe = models.FailureEvent(
            transaction_id=txn.id,
            gateway="razorpay",
            reason=error_code or "payment_failed",
            meta={
                "payment_id": payment_id,
                "order_id": order_id,
                "error_description": error_desc
            }
        )
        db.add(fe)
        db.commit()

        # Smart retry strategy
        from app.services.classifier import classify_event
        from app.services.smart_retry import calculate_smart_delays
        classification = classify_event(error_code, error_desc)
        delays = calculate_smart_delays(
            classification.get("schedule_strategy"),
            classification.get("delays_minutes")
        )

        # Check open attempt
        open_attempt = (
            db.query(models.RecoveryAttempt)
            .filter(
                models.RecoveryAttempt.transaction_id == txn.id,
                models.RecoveryAttempt.status.in_(["created", "sent", "scheduled"])
            )
            .first()
        )

        if not open_attempt:
            from secrets import token_urlsafe
            token = token_urlsafe(16)

            expiry_hours = 24 + (max(delays) // 60 if delays else 0)
            expires_at = datetime.utcnow() + timedelta(hours=expiry_hours)

            new_attempt = models.RecoveryAttempt(
                transaction_id=txn.id,
                transaction_ref=txn.transaction_ref,
                token=token,
                status="created",
                channel="email",
                expires_at=expires_at,
            )
            db.add(new_attempt)
            db.commit()
            db.refresh(new_attempt)

            # Schedule retries
            from app.tasks.retry_tasks import schedule_retry
            for d in delays:
                try:
                    schedule_retry(new_attempt.id, txn.org_id, delay_minutes=d)
                except:
                    pass

        return {"status": "ok", "failed": True}

    # -------------------------------------------------------
    # STEP 8 — Unknown or Ignored Event
    # -------------------------------------------------------
    return {"status": "ok", "ignored_event": event_type}
