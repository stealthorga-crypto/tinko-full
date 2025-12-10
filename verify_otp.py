import requests
import json

url = "http://127.0.0.1:8000/v1/auth/email/send-otp"
payload = {"email": "test@example.com", "intent": "login"}
headers = {"Content-Type": "application/json"}

try:
    print(f"Sending POST request to {url}...")
    response = requests.post(url, json=payload, headers=headers, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response Body: {response.text}")
except requests.exceptions.ConnectionError:
    print("Error: Connection refused. Is the backend running?")
except Exception as e:
    print(f"Error: {e}")
