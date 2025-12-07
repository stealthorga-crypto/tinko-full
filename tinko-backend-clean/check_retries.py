import sys
import os
from datetime import datetime

# Add project root to Python path
sys.path.append(os.getcwd())

from app.db import SessionLocal
from app.models import RecoveryAttempt, NotificationLog, Transaction


def check_retries():
    session = SessionLocal()
    try:
        with open("retry_output.txt", "w", encoding="utf-8") as f:
            f.write("\n========================================\n")
            f.write("🔍  TINKO RECOVERY ENGINE DEBUG REPORT\n")
            f.write("========================================\n")
            f.write(f"Generated at: {datetime.utcnow()} UTC\n")

            attempts = (
                session.query(RecoveryAttempt)
                .order_by(RecoveryAttempt.created_at.desc())
                .limit(10)
                .all()
            )

            if not attempts:
                f.write("\nNo recovery attempts found.\n")
                return

            for a in attempts:
                f.write("\n----------------------------------------\n")
                f.write(f"[Attempt ID: {a.id}]\n")
                f.write(f"  Created At : {a.created_at}\n")
                f.write(f"  Status     : {a.status}\n")
                f.write(f"  Token      : {a.token}\n")
                f.write(f"  Channel    : {a.channel}\n")
                f.write(f"  Expires At : {a.expires_at}\n")
                f.write(f"  Next Retry : {a.next_retry_at}\n")
                f.write(f"  Txn Ref    : {a.transaction_ref}\n")

                # Fetch transaction
                txn = (
                    session.query(Transaction)
                    .filter(Transaction.transaction_ref == a.transaction_ref)
                    .first()
                )
                if txn:
                    f.write(f"  Txn Amount : {txn.amount}\n")
                    f.write(f"  Org ID     : {txn.org_id}\n")

                # Notification logs
                logs = (
                    session.query(NotificationLog)
                    .filter(NotificationLog.recovery_attempt_id == a.id)
                    .all()
                )

                if logs:
                    f.write(f"  --> Notifications ({len(logs)}):\n")
                    for l in logs:
                        f.write(f"      [{l.channel.upper()}] {l.status}\n")
                        f.write(f"        Sent to : {l.recipient}\n")
                        if l.error_message:
                            f.write(f"        Error   : {l.error_message}\n")
                else:
                    f.write("  --> No notifications yet.\n")

            f.write("\n========================================\n")

    finally:
        session.close()


if __name__ == "__main__":
    check_retries()
