import os
import sys
from dotenv import load_dotenv

# Load env before importing app
load_dotenv()

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add app to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.main import app
from app.deps import get_db, get_current_user
from app.models import User, Organization

# Mock Auth
async def mock_get_current_user():
    # Return a dummy user object that mimics the SQLAlchemy model
    class MockUser:
        user_id = 1
        id = 1
        email = "test@example.com"
        full_name = "Test User"
        mobile_number = "1234567890"
        org_id = 1 # Assume org exists or will be created
        
    return MockUser()

app.dependency_overrides[get_current_user] = mock_get_current_user

client = TestClient(app)

def test_preview_endpoint():
    print("\n🧪 Testing /v1/onboarding/preview...")
    payload = {
        "business_name": "Test Gym",
        "business_type": "SERVICE",
        "product_description": "We sell premium gym memberships.",
        "voice_preference": "WITTY"
    }
    
    try:
        response = client.post("/v1/onboarding/preview", json=payload)
        if response.status_code == 200:
            data = response.json()
            if "subject" in data and "body" in data:
                print("✅ Preview Generated Successfully")
                print(f"   Subject: {data['subject']}")
                
                # Log to file
                with open("verify_result.txt", "w", encoding="utf-8") as f:
                    if "Action Required: Payment for" in data['subject']:
                        f.write("FALLBACK")
                        print("   ℹ️  Note: Returned FALLBACK template")
                    else:
                        f.write("AI_SUCCESS")
                        print("   ✨ Note: Returned AI Generated content")
                        
                print(f"   Body Preview: {data['body'][:50]}...")
            else:
                print("❌ Invalid Response Format")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_onboarding_sync():
    print("\n🧪 Testing /v1/customer/onboarding (Profile Sync)...")
    payload = {
        "business_name": "Test Gym Inc",
        "website": "https://gym.test",
        "email": "owner@gym.test",
        "industry": "SERVICE",
        "product_description": "We sell premium gym memberships.",
        "voice_preference": "WITTY"
    }
    
    try:
        response = client.post("/v1/customer/onboarding", json=payload)
        if response.status_code == 200:
            data = response.json()
            if data['onboarding_complete']:
                print("✅ Profile Synced Successfully")
            else:
                print("❌ Sync reported incomplete")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Starting AI Engine Verification")
    test_preview_endpoint()
    test_onboarding_sync()
