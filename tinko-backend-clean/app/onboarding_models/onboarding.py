from sqlalchemy import Column, String
from app.db import Base

class OnboardingStatus(Base):
    __tablename__ = "onboarding_status"

    user_id = Column(String, primary_key=True, index=True)
    gateway = Column(String, nullable=True)
    api_key = Column(String, nullable=True)
    secret_key = Column(String, nullable=True)
    status = Column(String, default="started", nullable=False)
    
    # Business Details
    store_name = Column(String, nullable=True)
    business_type = Column(String, nullable=True)
    support_email = Column(String, nullable=True)
    support_phone = Column(String, nullable=True)

    # Branding
    brand_color = Column(String, nullable=True)
    font_family = Column(String, nullable=True)
    voice_preference = Column(String, nullable=True)
