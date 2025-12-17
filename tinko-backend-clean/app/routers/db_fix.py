from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.deps import get_db

router = APIRouter()

@router.get("/fix-db-schema")
def fix_db_schema(db: Session = Depends(get_db)):
    """
    Temporary endpoint to manually add missing columns to the live DB.
    Call this once then delete.
    """
    try:
        # Array of ALTER statements to run safely
        statements = [
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS status VARCHAR DEFAULT 'started';",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS api_key VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS secret_key VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS gateway VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS store_name VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS business_type VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS support_email VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS support_phone VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS brand_color VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS font_family VARCHAR;",
            "ALTER TABLE onboarding_status ADD COLUMN IF NOT EXISTS voice_preference VARCHAR;",
            # Fix UUID mismatch - convert to VARCHAR to support integer IDs ('40')
            "ALTER TABLE onboarding_status ALTER COLUMN user_id TYPE VARCHAR;"
        ]

        results = []
        for stmt in statements:
            db.execute(text(stmt))
            results.append(f"Executed: {stmt}")
        
        db.commit()
        return {"status": "success", "migrations": results}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
