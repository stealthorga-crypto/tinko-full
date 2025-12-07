from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class BusinessType(str, Enum):
    SAAS = "SAAS"
    ECOMMERCE = "ECOMMERCE"
    EDTECH = "EDTECH"
    SERVICE = "SERVICE"

class VoicePreference(str, Enum):
    FRIENDLY = "FRIENDLY"
    WITTY = "WITTY"

class MerchantProfile(BaseModel):
    business_name: str
    business_type: BusinessType
    product_description: str = Field(..., description="Crucial context about what the business sells")
    voice_preference: VoicePreference
    brand_tone_modifiers: Optional[List[str]] = []

class EmailPreviewRequest(BaseModel):
    voice_preference: VoicePreference
    product_description: str
    business_name: str = "Acme Corp" # Default for preview if not provided
    business_type: BusinessType = BusinessType.SAAS # Default for preview
    customer_name: str = "Customer" # Default for preview

class EmailPreviewResponse(BaseModel):
    subject: str
    body: str
