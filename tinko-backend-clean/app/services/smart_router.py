from sqlalchemy.orm import Session
from app.models import Organization
import logging

logger = logging.getLogger(__name__)

class SmartRouter:
    """
    Intelligent routing logic to select the best payment gateway
    for a given recovery attempt.
    """
    
    @staticmethod
    def select_gateway(org: Organization, attempt_count: int = 1) -> dict:
        """
        Returns a dict with:
        {
            "provider": "razorpay" | "stripe",
            "creds": { ...credentials... }
        }
        """
        creds = org.gateway_credentials or {}
        
        # 1. Identify Available Gateways
        has_razorpay = "razorpay" in creds and creds["razorpay"].get("key_id")
        has_stripe = "stripe" in creds and creds["stripe"].get("access_token") # or publishable key
        
        # 2. Logic: Fallback after Attempt #1
        # If this is a retry (attempt > 1) and we have Stripe, try it.
        # This assumes the first failure was likely UPI/Gateway timeout on the primary.
        if attempt_count > 1 and has_stripe:
            logger.info(f"🔄 SmartRouter: Switching to Stripe for Org {org.id} (Attempt {attempt_count})")
            return {
                "provider": "stripe",
                "creds": creds["stripe"]
            }
            
        # 3. Default: Razorpay (India Preferred)
        if has_razorpay:
             return {
                "provider": "razorpay",
                "creds": creds["razorpay"]
            }
            
        # 4. Emergency: If only Stripe exists
        if has_stripe:
             return {
                "provider": "stripe",
                "creds": creds["stripe"]
            }
            
        # 5. No Gateway found
        logger.error(f"❌ SmartRouter: No configured gateway for Org {org.id}")
        return None

smart_router = SmartRouter()
