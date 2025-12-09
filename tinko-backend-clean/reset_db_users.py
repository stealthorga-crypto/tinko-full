import sys
import os

# Ensure the app module is importable
sys.path.append(os.getcwd())

from app.db import SessionLocal
from app.models import User, Organization, Transaction, ApiKey, UserSession, RecoveryAttempt, FailureEvent, NotificationLog

def reset_db():
    db = SessionLocal()
    try:
        print("🗑️  Starting clean up...")
        
        # Delete dependent tables first (just to be safe against foreign key constraints if cascades fail)
        print("Deleting NotificationLog...")
        db.query(NotificationLog).delete()
        
        print("Deleting FailureEvent...")
        db.query(FailureEvent).delete()
        
        print("Deleting RecoveryAttempt...")
        db.query(RecoveryAttempt).delete()
        
        print("Deleting Transaction...")
        db.query(Transaction).delete()
        
        print("Deleting ApiKey...")
        db.query(ApiKey).delete()
        
        print("Deleting UserSession...")
        db.query(UserSession).delete()
        
        print("Deleting remaining Users...")
        num_users = db.query(User).delete()
        print(f"Deleted {num_users} Users.")
        
        print("Deleting Organizations...")
        num_orgs = db.query(Organization).delete()
        print(f"Deleted {num_orgs} Organizations.")
        
        db.commit()
        print("✅ Database cleared successfully. You can now start fresh.")
        
    except Exception as e:
        print(f"❌ Error resetting DB: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_db()
