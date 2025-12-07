from app.db import SessionLocal
from app.models import User, Organization, Transaction
from sqlalchemy import text

def clear_data():
    db = SessionLocal()
    try:
        print("Clearing data...")
        # Delete in order of dependencies
        # Transactions depend on Organization
        num_trans = db.query(Transaction).delete()
        print(f"Deleted {num_trans} transactions")
        
        # Users depend on Organization
        num_users = db.query(User).delete()
        print(f"Deleted {num_users} users")
        
        # Organizations are the parent
        num_orgs = db.query(Organization).delete()
        print(f"Deleted {num_orgs} organizations")
        
        db.commit()
        print("Data cleared successfully.")
    except Exception as e:
        print(f"Error clearing data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    clear_data()
