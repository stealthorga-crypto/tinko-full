import psycopg2
from app.config.settings import settings

def add_branding_columns():
    try:
        conn = psycopg2.connect(settings.DATABASE_URL)
        cur = conn.cursor()
        
        # Check if brand_name exists
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='organizations' AND column_name='brand_name';")
        if not cur.fetchone():
            print("Adding brand_name column...")
            cur.execute("ALTER TABLE organizations ADD COLUMN brand_name VARCHAR(128);")
        else:
            print("brand_name column already exists.")

        # Check if logo_url exists
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='organizations' AND column_name='logo_url';")
        if not cur.fetchone():
            print("Adding logo_url column...")
            cur.execute("ALTER TABLE organizations ADD COLUMN logo_url VARCHAR(512);")
        else:
            print("logo_url column already exists.")

        conn.commit()
        cur.close()
        conn.close()
        print("Migration completed successfully.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    add_branding_columns()
