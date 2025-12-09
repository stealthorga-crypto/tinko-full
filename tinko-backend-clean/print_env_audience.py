import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

audience = os.getenv("AUTH0_AUDIENCE")
print(f"AUDIENCE_FROM_ENV: {audience}")
