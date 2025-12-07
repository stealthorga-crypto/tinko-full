import sys
import os
sys.path.append(os.getcwd())

from app.db import SessionLocal
from app.models import Organization

def list_orgs():
    session = SessionLocal()
    try:
        orgs = session.query(Organization).all()
        if not orgs:
            print("No organizations found.")
        else:
            for o in orgs:
                print(f"ID: {o.id} | Name: {o.name}")
    finally:
        session.close()

if __name__ == "__main__":
    list_orgs()
