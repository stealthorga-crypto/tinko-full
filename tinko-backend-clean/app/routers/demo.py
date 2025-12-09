from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from app.services.email_service import send_email
from app.routers.auth import get_current_active_user
from app.services.recovery_generator import generate_recovery_email
from app.schemas_pkg.merchant import BusinessType, VoicePreference

router = APIRouter()

class DemoTestRequest(BaseModel):
    email: str
    brand_name: str
    product_name: str
    amount: float
    brand_color: str
    voice_tone: str

@router.post("/send-test")
async def send_demo_test_email(payload: DemoTestRequest, current_user = Depends(get_current_active_user)):
    """
    Sends a simulated recovery email to the user for the interactive demo.
    """
    
    # Map raw string to Enum
    try:
        voice_pref = VoicePreference(payload.voice_tone)
    except ValueError:
        voice_pref = VoicePreference.FRIENDLY

    # Generate AI Content
    # We use defaults for business_type and product_description since the simple demo UI doesn't capture them yet.
    ai_content = await generate_recovery_email(
        business_name=payload.brand_name,
        business_type=BusinessType.SAAS,
        product_description=f"A subscription for {payload.product_name}",
        voice_preference=voice_pref,
        amount=f"₹{payload.amount}",
        product_name=payload.product_name,
        customer_name="Customer"
    )
    
    subject = ai_content.get("subject", f"Action Required: Payment Failed ({payload.brand_name})")
    body_text = ai_content.get("body", "Payment failed. Please retry.")
    
    # Convert newlines to breaks for HTML
    html_body_content = body_text.replace("\n", "<br>")

    # Simple HTML template for the demo
    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #eee; border-radius: 10px;">
        <div style="background-color: {payload.brand_color}; padding: 20px; text-align: center; border-radius: 10px 10px 0 0;">
            <h2 style="color: white; margin: 0;">{payload.brand_name}</h2>
        </div>
        <div style="padding: 30px;">
            <div style="font-size: 16px; color: #333; line-height: 1.5;">
                {html_body_content}
            </div>
            
            <div style="background-color: #f8fafc; padding: 20px; border-radius: 10px; margin: 20px 0; display: flex; align-items: center; gap: 15px;">
                <div style="font-weight: bold; font-size: 18px; color: {payload.brand_color};">
                    ₹{payload.amount}
                </div>
                <div style="color: #64748b;">for {payload.product_name}</div>
            </div>
            
            <a href="https://tinko.in/pay/demo" style="display: block; background-color: {payload.brand_color}; color: white; text-align: center; padding: 15px 30px; border-radius: 30px; text-decoration: none; font-weight: bold; margin-top: 30px;">
                Complete Payment &rarr;
            </a>
            
            <p style="font-size: 12px; color: #94a3b8; text-align: center; margin-top: 30px;">
                Secure payment powered by Tinko.
            </p>
        </div>
    </div>
    """

    # Text fallback
    text_content = body_text

    try:
        await send_email(
            to_email=payload.email,
            subject=subject,
            text=text_content,
            html=html_content,
            from_name=payload.brand_name,  # Use the brand name as sender
            background=False  # Send immediately for demo
        )
        return {"message": "Test email sent successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
