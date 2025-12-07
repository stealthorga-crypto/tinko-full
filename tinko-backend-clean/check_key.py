import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("OPENAI_API_KEY")
if key:
    print(f"✅ OPENAI_API_KEY found (starts with {key[:7]}...)")
else:
    print("❌ OPENAI_API_KEY not found in environment")
