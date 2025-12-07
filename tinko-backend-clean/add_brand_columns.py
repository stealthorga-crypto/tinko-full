import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load env
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    print("❌ DATABASE_URL not found in .env")
    exit(1)

def add_brand_columns():
    # Use autocommit isolation level
    engine = create_engine(DATABASE_URL).execution_options(isolation_level="AUTOCOMMIT")
    with engine.connect() as conn:
        print("Checking for 'brand_color' column...")
        try:
            conn.execute(text("ALTER TABLE organizations ADD COLUMN brand_color VARCHAR(32) DEFAULT '#0044CC'"))
            print("✅ Added 'brand_color'")
        except Exception as e:
            if "duplicate column" in str(e) or "already exists" in str(e):
                print("ℹ️ 'brand_color' already exists")
            else:
                print(f"❌ Error adding 'brand_color': {e}")

        print("Checking for 'font_family' column...")
        try:
            conn.execute(text("ALTER TABLE organizations ADD COLUMN font_family VARCHAR(64) DEFAULT 'sans-serif'"))
            print("✅ Added 'font_family'")
        except Exception as e:
            if "duplicate column" in str(e) or "already exists" in str(e):
                print("ℹ️ 'font_family' already exists")
            else:
                print(f"❌ Error adding 'font_family': {e}")

if __name__ == "__main__":
    add_brand_columns()
