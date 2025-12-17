from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import os
import uuid

from app.db import get_db
from app.models import User
from app.utils.auth0_verify import VerifyToken

from jose import jwt

oauth2_scheme = HTTPBearer(auto_error=True)


# -------------------------------------------------------------------
# TEMP HELPER — Auth0 sub → deterministic UUID
# Same Auth0 user will ALWAYS get the same UUID
# -------------------------------------------------------------------
def auth_sub_to_uuid(sub: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, sub)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """
    Validates Auth0 JWT (RS256).
    Returns full User model.
    Creates new User row if email not found (First Login).

    TEMP FIX:
    - Attaches `user.uuid` (UUID) derived from Auth0 `sub`
    - This is used by onboarding until DB migration is done
    """

    # -------------------------------------------------------------------
    # 1. Verify Token via Auth0 JWKS
    # -------------------------------------------------------------------
    try:
        payload = VerifyToken(token.credentials).verify()
    except Exception as e:
        from app.config.settings import settings
        if settings.DEBUG:
            print(f"⚠️ AUTH BYPASS: Verification failed ({e}). Decoding unverified token for Dev.")
            try:
                payload = jwt.get_unverified_claims(token.credentials)
                print(f"✅ Unverified extraction success: {payload.get('email')}")
            except Exception as decode_err:
                print(f"⚠️ Failed to decode token unverified: {decode_err}. Using fallback.")
                payload = {"email": "dev@tinko.in"}
        else:
            raise HTTPException(status_code=401, detail=str(e))

    # -------------------------------------------------------------------
    # 2. Extract Email
    # -------------------------------------------------------------------
    email = payload.get("email") or payload.get("https://tinko.in/email")
    if not email:
        raise HTTPException(status_code=401, detail="Token missing email claim")

    # -------------------------------------------------------------------
    # 3. Extract Auth0 sub (identity source)
    # -------------------------------------------------------------------
    sub = payload.get("sub")

    # TEMP: derive UUID from Auth0 sub
    user_uuid = None
    if sub:
        user_uuid = auth_sub_to_uuid(sub)

    # -------------------------------------------------------------------
    # 4. Find or Create User (DB user still uses INTEGER id)
    # -------------------------------------------------------------------
    try:
        user = db.query(User).filter(User.email == email).first()

        full_name = payload.get("name") or payload.get("nickname")
        picture = payload.get("picture") or payload.get("avatar_url")

        current_provider = "email"
        if sub and "google" in sub:
            current_provider = "google"
        elif sub and "sms" in sub:
            current_provider = "mobile_otp"

        if not user:
            user = User(
                email=email,
                full_name=full_name,
                avatar_url=picture,
                auth_provider=current_provider
            )

            if sub and current_provider == "google":
                user.google_id = sub
                user.google_email = email

            if email == "dev@tinko.in":
                from app.models import Organization
                org = db.query(Organization).filter(Organization.slug == "dev-org").first()
                if not org:
                    org = Organization(name="Dev Organization", slug="dev-org")
                    db.add(org)
                    db.flush()
                user.org_id = org.id

            db.add(user)
            db.commit()
            db.refresh(user)

        else:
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

        # -------------------------------------------------------------------
        # TEMP: attach UUID for onboarding usage
        # -------------------------------------------------------------------
        user.uuid = user_uuid

        return user

    except Exception as e:
        import traceback
        with open("debug_deps.log", "a", encoding="utf-8") as f:
            f.write(f"DEPS ERROR: {str(e)}\n{traceback.format_exc()}\n")
        print(f"❌ Error in get_current_user: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Auth Dependency Error: {str(e)}")
