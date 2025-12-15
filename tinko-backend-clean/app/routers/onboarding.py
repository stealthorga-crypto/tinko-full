# app/routers/onboarding.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.deps import get_db, get_current_user
from app.onboarding_models.onboarding import OnboardingStatus
from app.schemas_pkg.merchant import EmailPreviewRequest, EmailPreviewResponse
from app.services.recovery_generator import generate_recovery_email

router = APIRouter()   # ❗ NO prefix here – prefix is added in main.py


class GatewaySelectRequest(BaseModel):
    gateway: str


class GatewaySelectResponse(BaseModel):
    message: str
    next: str


class OnboardingStatusResponse(BaseModel):
    status: str   # not_started / gateway_selected / credentials_completed / completed
    next: str     # where frontend should navigate next


@router.get("/status", response_model=OnboardingStatusResponse)
def get_onboarding_status(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    record = (
        db.query(OnboardingStatus)
        .filter(OnboardingStatus.user_id == user.id)
        .first()
    )

    # No record = never started onboarding
    if not record:
        return OnboardingStatusResponse(
            status="not_started",
            next="/onboarding/gateway",
        )

    # Fully done – existing customer → straight to dashboard
    if record.status == "completed":
        return OnboardingStatusResponse(
            status="completed",
            next="/dashboard",
        )

    # Map intermediate states to correct next step
    if record.status == "gateway_selected":
        return OnboardingStatusResponse(
            status="gateway_selected",
            next="/onboarding/credentials",
        )

    if record.status == "credentials_completed":
        return OnboardingStatusResponse(
            status="credentials_completed",
            next="/onboarding/finish",
        )

    # Fallback – treat unknown as start
    return OnboardingStatusResponse(
        status=record.status or "not_started",
        next="/onboarding/gateway",
    )


@router.post("/gateway", response_model=GatewaySelectResponse)
def select_gateway(
    payload: GatewaySelectRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    record = (
        db.query(OnboardingStatus)
        .filter(OnboardingStatus.user_id == user.user_id)
        .first()
    )

    if not record:
        record = OnboardingStatus(
            user_id=user.user_id,
            gateway=payload.gateway,
            status="gateway_selected",
        )
        db.add(record)
    else:
        # 👇 IMPORTANT: if already completed, don't silently reset
        if record.status == "completed":
            return GatewaySelectResponse(
                message="Onboarding already completed",
                next="/dashboard",
            )

        record.gateway = payload.gateway
        record.status = "gateway_selected"

    db.commit()

    return GatewaySelectResponse(
        message="Gateway saved successfully",
        next="/onboarding/credentials",
    )


@router.post("/preview", response_model=EmailPreviewResponse)
async def preview_recovery_email(
    payload: EmailPreviewRequest,
    # user=Depends(get_current_user), # 🔓 Made public for landing page demo
):
    """
    Generates a real-time preview of the recovery email based on user input.
    """
    result = await generate_recovery_email(
        business_name=payload.business_name,
        business_type=payload.business_type,
        product_description=payload.product_description,
        voice_preference=payload.voice_preference,
        customer_name=payload.customer_name
    )
    
    return EmailPreviewResponse(
        subject=result.get("subject", ""),
        body=result.get("body", "")
    )

from pydantic import BaseModel, EmailStr
from typing import Optional

class BusinessInfoRequest(BaseModel):
    store_name: str
    business_type: str
    support_email: EmailStr
    support_phone: str

class BusinessInfoResponse(BaseModel):
    message: str
    next: str

@router.post("/business", response_model=BusinessInfoResponse)
def save_business_info(
    payload: BusinessInfoRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        record = (
            db.query(OnboardingStatus)
            .filter(OnboardingStatus.user_id == str(user.id))
            .first()
        )

        if not record:
            record = OnboardingStatus(user_id=str(user.id), status="not_started")
            db.add(record)

        # Save business info (add these columns in model if missing)
        record.store_name = payload.store_name
        record.business_type = payload.business_type
        record.support_email = payload.support_email
        record.support_phone = payload.support_phone

        # Move onboarding forward (you can decide status name)
        if record.status != "completed":
            record.status = "business_completed"

        db.commit()

        return BusinessInfoResponse(
            message="Business info saved",
            next="/onboarding/gateway"
        )
    except Exception as e:
        print(f"CRITICAL ONBOARDING ERROR: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Onboarding Backend Error: {str(e)}")
