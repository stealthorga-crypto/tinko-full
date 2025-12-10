# app/tasks/retry_tasks.py

"""
Lightweight placeholder retry task module.
This exists because older routers import from app.tasks.retry_tasks.
We no longer use Celery, so all functions run synchronously.

Later you can plug in:
 - Supabase Edge Functions
 - Cron triggers
 - n8n retry pipeline
 - In-process scheduler
"""

import logging

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# PROCESS RETRY QUEUE (used by router /v1/retry/trigger-due)
# ---------------------------------------------------------
def process_retry_queue():
    """
    Placeholder retry queue processor.
    Returns a simple status message.
    """
    logger.info("Retry queue processing started (stub).")

    # In the future: read pending retries from DB and process them.
    processed = 0

    logger.info("Retry queue processing finished (stub).")

    return {
        "message": "Retry queue processed (stub version).",
        "processed": processed
    }


# ---------------------------------------------------------
# UPDATE RETRY POLICY (used by retry_policies router)
# ---------------------------------------------------------
def update_retry_policy(policy_id: int, data: dict):
    """
    Stub: Update retry policy configuration.
    """
    logger.info(f"Updating retry policy (stub): {policy_id}")
    return {
        "message": "Retry policy update not implemented.",
        "policy_id": policy_id,
        "received_data": data
    }


# ---------------------------------------------------------
# SCHEDULE RETRY (used internally by recovery pipeline)
# ---------------------------------------------------------
from app.services.task_queue import register_task, enqueue_job

# ---------------------------------------------------------
# SCHEDULE RETRY (used internally by recovery pipeline)
# ---------------------------------------------------------

@register_task("execute_retry_attempt")
def execute_retry_attempt_task(attempt_id: int, org_id: int = None):
    """
    Execute retry attempt: Send recovery link via configured channel.
    """
    logger.info(f"Processing retry for attempt_id={attempt_id}")
    
    from app.db import SessionLocal
    from app import models
    from app.services.email_service import send_email
    from app.services.sms_service import send_recovery_sms
    import os

    db = SessionLocal()
    try:
        attempt = db.query(models.RecoveryAttempt).filter(models.RecoveryAttempt.id == attempt_id).first()
        if not attempt:
            logger.error(f"Attempt {attempt_id} not found")
            return

        txn = attempt.transaction
        if not txn:
            logger.error(f"Transaction for attempt {attempt_id} not found")
            return

        # Generate Link
        base_url = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8000")
        recovery_link = f"{base_url}/pay/retry/{attempt.token}"
        
        # Prepare Data
        amount_fmt = f"{txn.currency} {txn.amount/100:.2f}" if txn.amount else "Unknown Amount"
        merchant_name = txn.organization.name if txn.organization else "Tinko Merchant"
        
        # Send Notification
        success = False
        error_msg = None
        
        # Determine channels to use
        # Use Organization settings, fallback to attempt.channel
        channels = txn.organization.recovery_channels if txn.organization and txn.organization.recovery_channels else [attempt.channel]
        
        # Send Notifications
        results = {}
        
        # 1. EMAIL
        if "email" in channels and txn.customer_email:
            try:
                link_email = f"{recovery_link}?channel=email"
                
                # Dynamic Content
                product_desc = txn.description or "Your Order"
                product_img = txn.product_image or "https://via.placeholder.com/150?text=Product"
                failure_reason = "Bank network timeout" # Default
                if attempt.transaction.failure_events:
                    # Get the most recent failure reason
                    failure_reason = attempt.transaction.failure_events[-1].reason

                html_content = f"""
                <div style="font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 0; background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 8px;">
                    <!-- Header -->
                    <div style="padding: 20px; text-align: center; border-bottom: 1px solid #eee;">
                        <h2 style="margin: 0; color: #333;">Payment Failed</h2>
                    </div>

                    <!-- Product Section -->
                    <div style="padding: 30px 20px; text-align: center;">
                        <img src="{product_img}" alt="Product" style="max-width: 150px; height: auto; border-radius: 8px; margin-bottom: 20px;">
                        <h3 style="margin: 0 0 10px 0; color: #333;">{product_desc}</h3>
                        <p style="margin: 0; color: #666; font-size: 16px;">{amount_fmt}</p>
                    </div>

                    <!-- Failure Reason -->
                    <div style="background-color: #fff4f4; padding: 15px; margin: 0 20px; border-radius: 6px; border: 1px solid #ffebee;">
                        <p style="margin: 0; color: #d32f2f; font-size: 14px; text-align: center;">
                            <strong>Why it failed:</strong> {failure_reason}
                        </p>
                    </div>

                    <!-- Action -->
                    <div style="padding: 30px 20px; text-align: center;">
                        <p style="margin-bottom: 25px; color: #555;">
                            Don't worry! Your order is saved. You can complete the payment securely below.
                        </p>
                        <a href="{link_email}" style="background-color: #DE6B06; color: white; padding: 14px 28px; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 16px; display: inline-block;">Retry Payment Now</a>
                    </div>

                    <!-- Footer -->
                    <div style="padding: 20px; background-color: #f9f9f9; text-align: center; border-radius: 0 0 8px 8px; font-size: 12px; color: #888;">
                        <p style="margin: 0;">Sent by <strong>{merchant_name}</strong> via Tinko</p>
                        <p style="margin-top: 5px;">Link expires in 24 hours.</p>
                    </div>
                </div>
                """
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                
                loop.run_until_complete(send_email(
                    to_email=txn.customer_email,
                    subject=f"Action Required: Complete your purchase at {merchant_name}",
                    text=f"Your payment for {product_desc} failed. Retry here: {link_email}",
                    html=html_content,
                    background=False,
                    from_name=merchant_name # Use Merchant Name as Sender
                ))
                results["email"] = "sent"
            except Exception as e:
                logger.error(f"Email send failed: {e}")
                results["email"] = f"failed: {e}"

        # 2. SMS
        if "sms" in channels and txn.customer_phone:
            try:
                # Check if SMS is configured before attempting
                from app.services.sms_service import is_sms_available
                if not is_sms_available():
                    logger.warning("SMS service not configured, skipping SMS notification.")
                    results["sms"] = "skipped_no_config"
                else:
                    link_sms = f"{recovery_link}?channel=sms"
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)

                    res = loop.run_until_complete(send_recovery_sms(
                        mobile_number=txn.customer_phone,
                        recovery_link=link_sms,
                        amount=amount_fmt,
                        merchant=merchant_name,
                        channel="sms"
                    ))
                    if res.get("success"):
                        results["sms"] = "sent"
                    else:
                        results["sms"] = f"failed: {res.get('error')}"
            except Exception as e:
                logger.error(f"SMS send failed: {e}")
                results["sms"] = f"failed: {e}"

        # 3. WHATSAPP
        if "whatsapp" in channels and txn.customer_phone:
            try:
                link_wa = f"{recovery_link}?channel=whatsapp"
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)

                # Assuming send_recovery_sms handles 'whatsapp' channel arg correctly
                voice_pref = txn.organization.voice_preference if txn.organization else "PROFESSIONAL"
                
                # Try to get customer name from somewhere?
                # Currently txn has no name column. Use 'Customer' or maybe email user prefix
                customer_name = "Customer" 
                if txn.customer_email:
                    customer_name = txn.customer_email.split("@")[0]
                
                # Polish Order Ref for User (e.g. "shopify-1022" -> "#1022")
                raw_ref = txn.transaction_ref or "Order"
                friendly_ref = raw_ref.replace("shopify-", "#").replace("woo-", "#")
                
                res = loop.run_until_complete(send_recovery_sms(
                    mobile_number=txn.customer_phone,
                    recovery_link=link_wa,
                    amount=amount_fmt,
                    merchant=merchant_name,
                    channel="whatsapp",
                    voice_preference=voice_pref,
                    customer_name=customer_name,
                    order_ref=friendly_ref,
                    product_image=txn.product_image
                ))
                if res.get("success"):
                    results["whatsapp"] = "sent"
                else:
                    results["whatsapp"] = f"failed: {res.get('error')}"
            except Exception as e:
                logger.error(f"WhatsApp send failed: {e}")
                results["whatsapp"] = f"failed: {e}"
        
        # Update Attempt Status
        # If at least one sent, mark as sent
        if any(v == "sent" for v in results.values()):
            attempt.status = "sent"
        
        # Log Notifications (One log per channel)
        for ch, status in results.items():
            log = models.NotificationLog(
                recovery_attempt_id=attempt.id,
                channel=ch,
                recipient=txn.customer_email if ch == "email" else txn.customer_phone,
                status="sent" if status == "sent" else "failed",
                error_message=status if status != "sent" else None
            )
            db.add(log)
        
        db.commit()

    except Exception as e:
        logger.error(f"Retry task error: {e}")
    finally:
        db.close()

def schedule_retry(attempt_id: int, org_id: int = None, delay_minutes: int = 0):
    """
    Enqueue the retry attempt.
    """
    job_id = enqueue_job("execute_retry_attempt", {"attempt_id": attempt_id, "org_id": org_id}, delay_minutes=delay_minutes)
    logger.info(f"Retry attempt {attempt_id} enqueued: Job {job_id} (delay={delay_minutes}m)")
    return job_id
