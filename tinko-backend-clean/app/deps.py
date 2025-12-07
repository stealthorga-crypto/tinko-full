from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import os

from app.db import get_db
from app.models import User
from app.utils.auth0_verify import VerifyToken

oauth2_scheme = HTTPBearer(auto_error=True)

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Validates Auth0 JWT (RS256).
    Returns full User model.
    Creates new User row if email not found (First Login).
    """

    # 1. Verify Token via Auth0 JWKS
    try:
        payload = VerifyToken(token.credentials).verify()
    except Exception as e:
        # DEV BYPASS: If verification fails (e.g. opaque token) and we are in DEBUG mode,
        # return a dummy user to unblock development.
        from app.config.settings import settings
        if settings.DEBUG:
            print(f"⚠️ AUTH BYPASS: Ignoring token error: {e}")
            email = "dev@tinko.in"
            # Proceed to find/create user with this email
            payload = {"email": email}
        else:
            raise HTTPException(status_code=401, detail=str(e))

    # 2. Extract Email
    # Auth0 standard claims: 'email' might be in payload directly or namespaced
    email = payload.get("email")
    if not email:
        # Fallback for custom namespace if configured
        email = payload.get("https://tinko.in/email")
    
    if not email:
        raise HTTPException(status_code=401, detail="Token missing email claim")

    # 3. Find or Create User
    try:
        user = db.query(User).filter(User.email == email).first()

        if not user:
            # FIRST LOGIN SCENARIO
            # Create user row immediately so they have an ID
            user = User(email=email)
            # Assign a dummy org for dev user if needed
            if email == "dev@tinko.in":
                from app.models import Organization
                # Check if dev org exists
                org = db.query(Organization).filter(Organization.slug == "dev-org").first()
                if not org:
                    org = Organization(name="Dev Organization", slug="dev-org")
                    db.add(org)
                    db.flush()
                user.org_id = org.id
                
            db.add(user)
            db.commit()
            db.refresh(user)
            # Note: Onboarding status will be empty/null, so /onboarding/status will return "not_started"
        
        return user
    except Exception as e:
        print(f"❌ Error in get_current_user: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Auth Dependency Error: {str(e)}")
