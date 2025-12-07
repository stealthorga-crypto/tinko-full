import requests
import psycopg2
import os
from dotenv import load_dotenv
import json
import time
import hmac
import hashlib
import uuid

# Load environment variables
load_dotenv()

API_BASE = "http://127.0.0.1:8000"
DATABASE_URL = os.getenv("DATABASE_URL")
WEBHOOK_SECRET = os.getenv("RAZORPAY_WEBHOOK_SECRET")

if not WEBHOOK_SECRET:
    print("⚠️ RAZORPAY_WEBHOOK_SECRET not found in .env. Webhook simulation might fail if backend enforces it.")
    # We might need to set a dummy secret in backend if it's missing, but let's assume it's there or we can't test.

def get_db_connection():
    return psycopg2.connect(DATABASE_URL)

def setup_test_data():
    print("\n--- Setting up Test Data ---")
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Ensure Organization
    org_slug = "test-org-verify"
    cur.execute("SELECT id FROM organizations WHERE slug = %s;", (org_slug,))
    org = cur.fetchone()
    
    if not org:
        print(f"Creating test organization: {org_slug}")
        # Try inserting with minimal columns first, assuming defaults or nullable
        cur.execute("""
            INSERT INTO organizations (name, slug, is_active, created_at, updated_at)
            VALUES (%s, %s, %s, NOW(), NOW())
            RETURNING id;
        """, ("Test Org Verify", org_slug, True))
        org_id = cur.fetchone()[0]
    else:
        org_id = org[0]
        print(f"Using existing organization ID: {org_id}")
        
    # 2. Create Transaction
    txn_ref = f"txn_verify_{uuid.uuid4().hex[:8]}"
    print(f"Creating test transaction: {txn_ref}")
    
    cur.execute("""
        INSERT INTO transactions (transaction_ref, amount, currency, org_id, customer_email, created_at, updated_at)
        VALUES (%s, 499900, 'INR', %s, 'test_verify@example.com', NOW(), NOW())
        RETURNING id;
    """, (txn_ref, org_id))
    txn_id = cur.fetchone()[0]
    
    conn.commit()
    cur.close()
    conn.close()
    
    return org_id, txn_id, txn_ref

def simulate_webhook(txn_ref):
    print("\n--- Simulating Payment Failure Webhook ---")
    webhook_url = f"{API_BASE}/v1/webhooks/razorpay/razorpay"
    
    payment_id = f"pay_{uuid.uuid4().hex[:8]}"
    
    # Mock Razorpay Payment Failed Payload
    # We use 'notes.receipt' to match the transaction_ref as per backend logic
    payload_dict = {
        "event": "payment.failed",
        "payload": {
            "payment": {
                "entity": {
                    "id": payment_id,
                    "amount": 499900,
                    "currency": "INR",
                    "status": "failed",
                    "order_id": "order_dummy_123", 
                    "email": "test_verify@example.com",
                    "contact": "+919876543210",
                    "error_code": "BAD_REQUEST_ERROR",
                    "error_description": "Payment failed due to timeout",
                    "notes": {
                        "receipt": txn_ref
                    }
                }
            }
        }
    }
    
    payload_body = json.dumps(payload_dict)
    
    # Generate Signature
    if WEBHOOK_SECRET:
        signature = hmac.new(WEBHOOK_SECRET.encode(), payload_body.encode(), hashlib.sha256).hexdigest()
    else:
        signature = "dummy_signature"
        
    headers = {
        "Content-Type": "application/json",
        "X-Razorpay-Signature": signature
    }
    
    try:
        res = requests.post(webhook_url, data=payload_body, headers=headers)
        print(f"Webhook Response: {res.status_code} - {res.text}")
        
        if res.status_code == 200:
            print("[OK] Webhook processed successfully.")
            return True
        else:
            print(f"[FAIL] Webhook processing failed: {res.text}")
            return False
    except Exception as e:
        print(f"[FAIL] Error sending webhook: {e}")
        return False

def verify_results(txn_id):
    print("\n--- Verifying Database Records ---")
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Check Transaction Update (razorpay_payment_id should be updated)
    cur.execute("SELECT razorpay_payment_id FROM transactions WHERE id = %s;", (txn_id,))
    txn = cur.fetchone()
    if txn and txn[0]:
        print(f"[OK] Transaction updated with Payment ID: {txn[0]}")
    else:
        print("[WARN] Transaction NOT updated with Payment ID.")

    # Check Failure Event
    cur.execute("SELECT reason, gateway FROM failure_events WHERE transaction_id = %s;", (txn_id,))
    fe = cur.fetchone()
    if fe:
        print(f"[OK] Failure Event logged: Gateway={fe[1]}, Reason={fe[0]}")
    else:
        print("[FAIL] Failure Event NOT found.")

    # Check Recovery Attempt
    cur.execute("SELECT id, status, token FROM recovery_attempts WHERE transaction_id = %s;", (txn_id,))
    recovery = cur.fetchone()
    
    if recovery:
        print(f"[OK] Recovery Attempt created: ID={recovery[0]}, Status={recovery[1]}")
        print(f"   Recovery Token: {recovery[2]}")
    else:
        print("[FAIL] Recovery Attempt NOT found.")
        
    cur.close()
    conn.close()

if __name__ == "__main__":
    try:
        org_id, txn_id, txn_ref = setup_test_data()
        if simulate_webhook(txn_ref):
            time.sleep(2) # Wait for async processing
            verify_results(txn_id)
    except Exception as e:
        print(f"[FAIL] Test failed with exception: {e}")
