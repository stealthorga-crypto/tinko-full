from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import os

from app.db import get_db
from app.models import User
from app.utils.auth0_verify import VerifyToken

oauth2_scheme = HTTPBearer(auto_error=True)

from jose import jwt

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
            print(f"⚠️ AUTH BYPASS: Verification failed ({e}). Decoding unverified token for Dev.")
            try:
                # Try to decode without verification to get real user data
                payload = jwt.get_unverified_claims(token.credentials)
                print(f"✅ Unverified extraction success: {payload.get('email')}")
            except Exception as decode_err:
                print(f"⚠️ Failed to decode token unverified: {decode_err}. Using fallback.")
                payload = {"email": "dev@tinko.in"}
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

        # Extract extra fields from Auth0 payload
        # Common Auth0 standard claims for name/picture
        full_name = payload.get("name") or payload.get("nickname")
        picture = payload.get("picture") or payload.get("avatar_url")
        
        # Social login ID (sub) -> usually "google-oauth2|..."
        sub = payload.get("sub")
        
        # Determine Auth Provider
        current_provider = "email"
        if sub and "google" in sub:
            current_provider = "google"
        elif sub and "sms" in sub:
            current_provider = "mobile_otp"

        if not user:
            # FIRST LOGIN SCENARIO
            # Create user row immediately so they have an ID
            user = User(
                email=email,
                full_name=full_name,
                avatar_url=picture,
                auth_provider=current_provider
            )
            
            if sub and current_provider == "google":
                user.google_id = sub
                user.google_email = email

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
        
        else:
            # UPDATE EXISTING USER (if fields missing or newer info)
            is_modified = False
            
            if not user.full_name and full_name:
                user.full_name = full_name
                is_modified = True
            
            if not user.avatar_url and picture:
                user.avatar_url = picture
                is_modified = True
                
            if sub and current_provider == "google" and not user.google_id:
                user.google_id = sub
                user.auth_provider = "google" 
                is_modified = True
            
            if is_modified:
                db.commit()
                db.refresh(user)
        
        return user
    except Exception as e:
        import traceback
        with open("debug_deps.log", "a", encoding="utf-8") as f:
             f.write(f"DEPS ERROR: {str(e)}\n{traceback.format_exc()}\n")
        print(f"❌ Error in get_current_user: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Auth Dependency Error: {str(e)}")
