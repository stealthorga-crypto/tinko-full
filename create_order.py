import requests
from requests.auth import HTTPBasicAuth

KEY_ID = "rzp_test_Rn5jfxOhEof1jS"
KEY_SECRET = "yZAVG2rgvH5kid53NWyeelRU"

url = "https://api.razorpay.com/v1/orders"

payload = {
    "amount": 50000,        # Rs 500
    "currency": "INR",
    "receipt": "tinko_test_001",
    "payment_capture": 1
}

response = requests.post(
    url,
    auth=HTTPBasicAuth(KEY_ID, KEY_SECRET),
    json=payload
)

print("STATUS:", response.status_code)
print("RESPONSE:", response.json())
