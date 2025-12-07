import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Add app to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models import User, Organization
from app.db import Base

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/tinko")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_user():
    db = SessionLocal()
    try:
        email = "test@example.com"
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            print(f"Creating user {email}...")
            # Create Org first
            org = db.query(Organization).filter(Organization.slug == "test-org").first()
            if not org:
                org = Organization(name="Test Org", slug="test-org")
                db.add(org)
                db.commit()
                db.refresh(org)
                print(f"Created Org: {org.name}")
            
            user = User(
                email=email,
                full_name="Test User",
                mobile_number="1234567890",
                org_id=org.id
            )
            db.add(user)
            db.commit()
            print("✅ User created successfully")
        else:
            print("ℹ️ User already exists")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_user()
