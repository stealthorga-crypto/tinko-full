from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.models import RecoveryAttempt, Transaction, NotificationLog
from app.recovery.recovery_links import create_retry_order

# Retry Schedule: Minutes after failure
RETRY_DELAYS = {
    1: 0,   # Immediate
    2: 2,   # +2 mins
    3: 5,   # +5 mins
    4: 15   # +15 mins
}

def schedule_retry(transaction_id: int, db: Session):
    """
    Determines if a retry is needed and schedules it.
    """
    txn = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not txn:
        return

    # Check existing attempts
    attempts = db.query(RecoveryAttempt).filter(
        RecoveryAttempt.transaction_id == transaction_id
    ).count()
    
    next_attempt_num = attempts + 1
    
    if next_attempt_num > 4:
        print(f"Max retries reached for txn {transaction_id}")
        return

    delay_minutes = RETRY_DELAYS.get(next_attempt_num, 60)
    run_at = datetime.now(timezone.utc) + timedelta(minutes=delay_minutes)
    
    print(f"Scheduling retry #{next_attempt_num} for txn {transaction_id} at {run_at}")
    
    # In a real system, this would push a job to a queue (Celery/BullMQ)
    # job_queue.enqueue("process_retry", transaction_id, run_at=run_at)
    
    # For this synchronous demo, we might just create the attempt record
    # to indicate it's "scheduled"
    
    # Logic to actually execute the retry (send link) would be in the worker
    pass

def execute_retry(transaction_id: int, db: Session):
    """
    Actually performs the retry action: generates link and sends notification.
    """
    # 1. Create fresh order
    try:
        order = create_retry_order(transaction_id, db)
    except Exception as e:
        print(f"Failed to create retry order: {e}")
        return

    # 2. Create Recovery Record
    import secrets
    token = secrets.token_urlsafe(32)
    
    recovery = RecoveryAttempt(
        transaction_id=transaction_id,
        channel="email", # Defaulting to email
        token=token,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        status="sent",
        retry_count=db.query(RecoveryAttempt).filter(RecoveryAttempt.transaction_id==transaction_id).count() + 1
    )
    db.add(recovery)
    db.commit()
    
    # 3. Send Notification (Mock)
    print(f"Retry sent! Token: {token}")
