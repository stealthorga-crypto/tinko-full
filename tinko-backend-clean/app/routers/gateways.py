from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.db import get_db
from app.models import Organization, User
from app.deps import get_current_user
from app.services.oauth_service import oauth_service

router = APIRouter(tags=["Gateways"])


# =========================
# MODELS
# =========================

class ManualGatewayConfig(BaseModel):
    gateway: str
    key_id: str
    key_secret: str


# =========================
# EASY CONNECT (OAUTH)
# =========================

@router.get("/connect/{provider}")
def connect_gateway(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if provider != "razorpay":
        raise HTTPException(status_code=400, detail="Only Razorpay is supported for OAuth currently.")

    if not current_user.org_id:
        raise HTTPException(status_code=400, detail="User does not belong to an organization.")

    auth_url = oauth_service.get_razorpay_auth_url(current_user.org_id)
    return {"redirect_url": auth_url}


@router.get("/callback/{provider}")
def gateway_callback(
    provider: str,
    code: str,
    state: str,
    db: Session = Depends(get_db)
):
    if provider != "razorpay":
        raise HTTPException(status_code=400, detail="Invalid provider.")

    try:
        org_id = int(state.split("_")[0])
    except (ValueError, IndexError):
        raise HTTPException(status_code=400, detail="Invalid state parameter.")

    try:
        token_data = oauth_service.exchange_razorpay_token(code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {str(e)}")

    try:
        oauth_service.create_razorpay_webhook(org_id, token_data["access_token"])
    except Exception as e:
        print(f"Warning: Failed to auto-create webhook: {e}")

    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found.")

    creds = org.gateway_credentials or {}
    creds[provider] = {
        "auth_type": "oauth",
        "access_token": token_data.get("access_token"),
        "refresh_token": token_data.get("refresh_token"),
        "expires_in": token_data.get("expires_in"),
        "token_type": token_data.get("token_type")
    }

    gateways = org.payment_gateways or []
    if provider not in gateways:
        gateways.append(provider)
        org.payment_gateways = gateways

    org.gateway_credentials = creds
    db.commit()

    return {"status": "success", "message": f"Connected to {provider} successfully!"}


# =========================
# MANUAL CONNECT (TEST MODE)
# =========================

@router.post("/manual-connect")
def manual_connect_gateway(
    config: ManualGatewayConfig,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Manually connects a payment gateway in TEST mode.
    This bypasses Easy Connect to unblock Magic Link testing.
    """

    # TEMP: allow gateway connection during onboarding
    org_id = current_user.org_id or current_user.id

    if not config.key_id or not config.key_secret:
        raise HTTPException(
            status_code=400,
            detail="Invalid credentials. Key ID and Secret are required."
        )

    # Try fetching org (may not exist yet)
    org = db.query(Organization).filter(Organization.id == org_id).first()

    # Create TEMP org if missing (safe for MVP)
    if not org:
        org = Organization(
            id=org_id,
            name="Temp Organization",
            owner_id=current_user.id,
            gateway_credentials={},
            payment_gateways=[]
        )
        db.add(org)
        db.commit()
        db.refresh(org)

    provider = config.gateway.lower()
    mode = "test"

    creds = org.gateway_credentials or {}
    creds[provider] = {
        "auth_type": "manual",
        "key_id": config.key_id,
        "key_secret": config.key_secret,  # TODO: encrypt later
        "mode": mode,
        "is_active": True
    }

    gateways = org.payment_gateways or []
    if provider not in gateways:
        gateways.append(provider)
        org.payment_gateways = gateways

    org.gateway_credentials = creds
    db.commit()

    return {
        "status": "success",
        "message": f"Connected to {provider} (Test Mode) successfully!"
    }
