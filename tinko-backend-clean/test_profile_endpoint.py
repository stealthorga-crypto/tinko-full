import requests
import jwt # PyJWT
import time

# 1. Forge a mock token
payload = {
    "sub": "auth0|123456",
    "email": "sadish.sugumaran@gmail.com",
    "name": "Sadish",
    "iat": int(time.time()),
    "exp": int(time.time()) + 3600
}
# We use a dummy secret because backend in DEBUG mode will fallback to unverified decoding if verification fails
# provided the structure is valid.
token = jwt.encode(payload, "dummy_secret", algorithm="HS256")

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

data = {
    "full_name": "Sadish Test",
    "business_name": "Test Biz",
    "phone": "9999999999"
}

print("Sending POST /v1/customer/profile...")
try:
    r = requests.post("http://127.0.0.1:8000/v1/customer/profile", json=data, headers=headers)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.text}")
except Exception as e:
    print(f"Request Failed: {e}")
