# app/routers/onboarding.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.deps import get_db, get_current_user
from app.onboarding_models.onboarding import OnboardingStatus
from app.schemas_pkg.merchant import EmailPreviewRequest, EmailPreviewResponse
from app.services.recovery_generator import generate_recovery_email

router = APIRouter()  # prefix is added in main.py


# -------------------------------------------------------------------
# Schemas
# -------------------------------------------------------------------

class GatewaySelectRequest(BaseModel):
    gateway: str


class GatewaySelectResponse(BaseModel):
    message: str
    next: str


class OnboardingStatusResponse(BaseModel):
    status: str
    next: str


class BusinessInfoRequest(BaseModel):
    store_name: str
    business_type: str
    support_email: EmailStr
    support_phone: str


class BusinessInfoResponse(BaseModel):
    message: str
    next: str


class BrandingRequest(BaseModel):
    brand_color: str
    font_family: str
    voice_preference: str


class BrandingResponse(BaseModel):
    message: str
    next: str


# -------------------------------------------------------------------
# Routes
# -------------------------------------------------------------------

@router.get("/status", response_model=OnboardingStatusResponse)
def get_onboarding_status(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    # 🔐 Defensive guard
    if not getattr(user, "uuid", None):
        raise HTTPException(
            status_code=401,
            detail="User UUID missing (auth sub not available)",
        )

    record = (
        db.query(OnboardingStatus)
        .filter(OnboardingStatus.user_id == user.uuid)
        .first()
    )

    if not record:
        return OnboardingStatusResponse(
            status="not_started",
            next="/onboarding/business",
        )

    if record.status == "completed":
        return OnboardingStatusResponse(
            status="completed",
            next="/dashboard",
        )

    if record.status == "business_completed":
        return OnboardingStatusResponse(
            status="business_completed",
            next="/onboarding/branding",
        )

    if record.status == "branding_completed":
        return OnboardingStatusResponse(
            status="branding_completed",
            next="/onboarding/gateway",
        )

    if record.status == "gateway_selected":
        return OnboardingStatusResponse(
            status="gateway_selected",
            next="/onboarding/credentials",
        )

    return OnboardingStatusResponse(
        status=record.status,
        next="/onboarding/business",
    )


# -------------------------------------------------------------------
# Business Info
# -------------------------------------------------------------------

@router.post("/business", response_model=BusinessInfoResponse)
def save_business_info(
    payload: BusinessInfoRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    if not getattr(user, "uuid", None):
        raise HTTPException(
            status_code=401,
            detail="User UUID missing (auth sub not available)",
        )

    try:
        record = (
            db.query(OnboardingStatus)
            .filter(OnboardingStatus.user_id == user.uuid)
            .first()
        )

        if not record:
            record = OnboardingStatus(
                user_id=user.uuid,
                status="not_started",
            )
            db.add(record)

        record.store_name = payload.store_name
        record.business_type = payload.business_type
        record.support_email = payload.support_email
        record.support_phone = payload.support_phone
        record.status = "business_completed"

        db.commit()

        return BusinessInfoResponse(
            message="Business info saved",
            next="/onboarding/branding",
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Onboarding Backend Error: {str(e)}",
        )


# -------------------------------------------------------------------
# Branding & Voice
# -------------------------------------------------------------------

@router.post("/branding", response_model=BrandingResponse)
def save_branding(
    payload: BrandingRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    if not getattr(user, "uuid", None):
        raise HTTPException(
            status_code=401,
            detail="User UUID missing (auth sub not available)",
        )

    record = (
        db.query(OnboardingStatus)
        .filter(OnboardingStatus.user_id == user.uuid)
        .first()
    )

    if not record:
        record = OnboardingStatus(
            user_id=user.uuid,
            status="not_started",
        )
        db.add(record)

    record.brand_color = payload.brand_color
    record.font_family = payload.font_family
    record.voice_preference = payload.voice_preference
    record.status = "branding_completed"

    db.commit()

    return BrandingResponse(
        message="Branding saved",
        next="/onboarding/gateway",
    )


# -------------------------------------------------------------------
# Gateway Selection
# -------------------------------------------------------------------

@router.post("/gateway", response_model=GatewaySelectResponse)
def select_gateway(
    payload: GatewaySelectRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    if not getattr(user, "uuid", None):
        raise HTTPException(
            status_code=401,
            detail="User UUID missing (auth sub not available)",
        )

    record = (
        db.query(OnboardingStatus)
        .filter(OnboardingStatus.user_id == user.uuid)
        .first()
    )

    if not record:
        record = OnboardingStatus(
            user_id=user.uuid,
            gateway=payload.gateway,
            status="gateway_selected",
        )
        db.add(record)
    else:
        record.gateway = payload.gateway
        record.status = "gateway_selected"

    db.commit()

    return GatewaySelectResponse(
        message="Gateway saved successfully",
        next="/onboarding/credentials",
    )


# -------------------------------------------------------------------
# Live Message Preview (used by split-screen UI)
# -------------------------------------------------------------------

@router.post("/preview", response_model=EmailPreviewResponse)
async def preview_recovery_email(
    payload: EmailPreviewRequest,
):
    """
    Generates a real-time preview of the recovery email
    Merchant voice only. Tinko appears only as footer.
    """
    result = await generate_recovery_email(
        business_name=payload.business_name,
        business_type=payload.business_type,
        product_description=payload.product_description,
        voice_preference=payload.voice_preference,
        customer_name=payload.customer_name,
    )

    return EmailPreviewResponse(
        subject=result.get("subject", ""),
        body=result.get("body", ""),
    )
