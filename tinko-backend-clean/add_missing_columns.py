import sys
import os
from sqlalchemy import text, inspect

# Add project root to Python path
sys.path.append(os.getcwd())

from app.db import engine

def check_columns():
    print("--- 🔍 Verifying Database Schema (Transactions) ---")
    
    inspector = inspect(engine)
    columns = [c['name'] for c in inspector.get_columns('transactions')]
    print(f"Existing columns: {columns}")
    
    missing = []
    if 'service_fee' not in columns:
        missing.append('service_fee')
    if 'net_amount' not in columns:
        missing.append('net_amount')
    if 'description' not in columns:
        missing.append('description')
    if 'product_image' not in columns:
        missing.append('product_image')
        
    if missing:
        print(f"❌ MISSING COLUMNS: {missing}")
        print("Attempting to add them now...")
        with engine.connect() as conn:
            for col in missing:
                try:
                    if col == 'service_fee':
                        conn.execute(text("ALTER TABLE transactions ADD COLUMN service_fee INTEGER DEFAULT 0;"))
                    elif col == 'net_amount':
                        conn.execute(text("ALTER TABLE transactions ADD COLUMN net_amount INTEGER DEFAULT 0;"))
                    elif col == 'description':
                        conn.execute(text("ALTER TABLE transactions ADD COLUMN description VARCHAR(512);"))
                    elif col == 'product_image':
                        conn.execute(text("ALTER TABLE transactions ADD COLUMN product_image VARCHAR(512);"))
                    print(f"✔ Added {col}")
                except Exception as e:
                    print(f"⚠ Failed to add {col}: {e}")
            conn.commit()
    else:
        print("✅ All required columns are present.")

if __name__ == "__main__":
    check_columns()
