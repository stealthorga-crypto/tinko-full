import sys
import requests
import time

print("--- 1. Checking Syntax of modified file ---")
try:
    from app.routers import customer_api
    print("✅ Syntax check passed: app.routers.customer_api imported successfully.")
except Exception as e:
    print(f"❌ Syntax Error in app.routers.customer_api: {e}")
    sys.exit(1)

print("\n--- 2. Checking Backend Connectivity ---")
try:
    r = requests.get("http://127.0.0.1:8000/health", timeout=2)
    if r.status_code == 200:
        print("✅ Backend is UP and reachable (200 OK).")
    else:
        print(f"⚠️ Backend returned status: {r.status_code}")
except requests.exceptions.ConnectionError:
    print("❌ Connection Refused: Backend seems to be DOWN.")
    print("👉 Please ensure the backend server is running.")
except Exception as e:
    print(f"❌ Connection Error: {e}")
