import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/tinko")

def check_columns():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        
        print("🔌 Connected to database...")
        
        # Check columns in organizations table
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'organizations' 
            AND column_name IN ('product_description', 'voice_preference');
        """)
        
        columns = {row[0]: row[1] for row in cur.fetchall()}
        
        if 'product_description' in columns:
            print(f"✅ product_description exists ({columns['product_description']})")
        else:
            print("❌ product_description MISSING")
            
        if 'voice_preference' in columns:
            print(f"✅ voice_preference exists ({columns['voice_preference']})")
        else:
            print("❌ voice_preference MISSING")

        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_columns()
