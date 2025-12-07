import sys
import os
sys.path.append(os.getcwd())

from app.db import SessionLocal
from app.models import Organization

def create_test_org():
    session = SessionLocal()
    try:
        # Check if exists
        existing = session.query(Organization).filter(Organization.slug == "test-org").first()
        if existing:
            print(f"Test Org already exists. ID: {existing.id}")
            return

        org = Organization(
            name="Test Organization",
            slug="test-org",
            payment_gateways=["razorpay"],
            gateway_credentials={"razorpay": {"key_id": "rzp_test_123", "key_secret": "secret"}},
            recovery_channels=["email", "sms"]
        )
        session.add(org)
        session.commit()
        session.refresh(org)
        print(f"Created Test Org. ID: {org.id}")
    finally:
        session.close()

if __name__ == "__main__":
    create_test_org()
