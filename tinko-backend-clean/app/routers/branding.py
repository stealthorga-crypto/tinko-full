from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from typing import Optional

from app.deps import get_db, get_current_user
from app.models import Organization

router = APIRouter()

class BrandingUpdateRequest(BaseModel):
    brand_name: Optional[str] = None
    logo_url: Optional[str] = None

class BrandingResponse(BaseModel):
    brand_name: Optional[str]
    logo_url: Optional[str]

@router.get("", response_model=BrandingResponse)
def get_branding(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    org = db.query(Organization).filter(Organization.id == user.org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    return BrandingResponse(
        brand_name=org.brand_name,
        logo_url=org.logo_url
    )

@router.post("", response_model=BrandingResponse)
def update_branding(
    payload: BrandingUpdateRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    org = db.query(Organization).filter(Organization.id == user.org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    if payload.brand_name is not None:
        org.brand_name = payload.brand_name
    if payload.logo_url is not None:
        org.logo_url = payload.logo_url
    
    db.commit()
    db.refresh(org)
    
    return BrandingResponse(
        brand_name=org.brand_name,
        logo_url=org.logo_url
    )
