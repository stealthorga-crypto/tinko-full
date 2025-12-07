import os
import psycopg2
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

# Get DB URL from env or use default
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/tinko")

def add_columns():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        print("🔌 Connected to database...")
        
        # Add product_description
        try:
            cur.execute("ALTER TABLE organizations ADD COLUMN product_description VARCHAR(1024);")
            print("✅ Added product_description column")
        except psycopg2.errors.DuplicateColumn:
            print("ℹ️ product_description column already exists")
            conn.rollback()
        else:
            conn.commit()
            
        # Add voice_preference
        try:
            cur.execute("ALTER TABLE organizations ADD COLUMN voice_preference VARCHAR(32) DEFAULT 'FRIENDLY';")
            print("✅ Added voice_preference column")
        except psycopg2.errors.DuplicateColumn:
            print("ℹ️ voice_preference column already exists")
            conn.rollback()
        else:
            conn.commit()

        cur.close()
        conn.close()
        print("🎉 Schema update complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    add_columns()
