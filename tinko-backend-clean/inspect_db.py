from app.config.settings import settings
from sqlalchemy import create_engine, inspect

# Use the database URL from settings
DATABASE_URL = settings.DATABASE_URL
# If using sqlite, we might need to adjust the path if it's relative
if "sqlite" in DATABASE_URL and "///./" in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("///./", "///")

engine = create_engine(DATABASE_URL)
inspector = inspect(engine)

columns = [c['name'] for c in inspector.get_columns('organizations')]
print(f"Columns in organizations table: {columns}")

required_columns = ['payment_gateways', 'recovery_channels', 'gateway_credentials']
missing = [col for col in required_columns if col not in columns]

if missing:
    print(f"Missing columns: {missing}")
else:
    print("All required columns exist.")
