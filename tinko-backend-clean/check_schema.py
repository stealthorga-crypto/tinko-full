import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

def check_schema():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'organizations';
    """)
    columns = cur.fetchall()
    print("Columns in 'organizations' table:")
    for col in columns:
        print(f"- {col[0]} ({col[1]})")
    conn.close()

if __name__ == "__main__":
    check_schema()
