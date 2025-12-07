from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import uuid

from app.deps import get_db, get_current_user
from app import models

router = APIRouter()


class TestMagicLinkPayload(BaseModel):
    email: EmailStr
    gateway: str | None = None
    brand_name: str = "Nykaa Fashion"
    brand_color: str = "#fc2779"
    font_family: str = "Helvetica Neue, Helvetica, Arial, sans-serif"
    product_name: str = "L'Oreal Paris Revitalift Hyaluronic Acid Serum"
    amount: float = 100.00  # New field
    customer_name: str = "Customer" # New field
    # AI Params
    business_type: str = "ECOMMERCE"
    voice_preference: str = "FRIENDLY"
    product_description: str | None = None


@router.post("/test-magic-link")
async def send_test_magic_link(
    payload: TestMagicLinkPayload,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Generates a magic link and sends a test email (Simulated).
    """
    try:
        from app.services.email_service import send_email
        from app.services.recovery_generator import generate_recovery_email

        # 2. Create a Dummy Transaction
        txn_amount_paise = int(payload.amount * 100)
        txn = models.Transaction(
            org_id=user.org_id,
            amount=txn_amount_paise,
            currency="INR",
            # status="failed", # Transaction model might not have status
            customer_email=payload.email,
            customer_phone="9999999999",
            description="Test Transaction",
            transaction_ref=f"test_{uuid.uuid4().hex[:8]}",
            razorpay_payment_id=f"pay_{uuid.uuid4().hex[:10]}"
        )
        db.add(txn)
        db.commit()
        db.refresh(txn)

        # 3. Create Recovery Attempt
        token = uuid.uuid4().hex
        attempt = models.RecoveryAttempt(
            transaction_id=txn.id,
            token=token,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            status="sent"
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)

        # Simulation Details
        merchant_name = payload.brand_name
        brand_color = payload.brand_color
        font_family = payload.font_family
        
        # Construct URL with Branding
        # POINT TO LOCALHOST for testing
        import urllib.parse
        params = {
            "token": token,
            "brand_name": merchant_name,
            "brand_color": brand_color,
            "font_family": font_family
        }
        query_string = urllib.parse.urlencode(params)
        magic_link = f"http://127.0.0.1:5501/tinko_prelaunch_landing_page/pay.html?{query_string}"

        product_name = payload.product_name
        product_image = "https://images-static.nykaa.com/media/catalog/product/tr:w-220,h-220,cm-pad_resize/8/9/8992304036391_1_.jpg"
        customer_name = payload.customer_name
        amount_display = f"₹{payload.amount:.2f}"

        # Generate AI Content
        from app.schemas_pkg.merchant import BusinessType, VoicePreference
        
        # Convert strings to Enums
        try:
            b_type = BusinessType(payload.business_type)
        except ValueError:
            b_type = BusinessType.ECOMMERCE
            
        try:
            v_pref = VoicePreference(payload.voice_preference)
        except ValueError:
            v_pref = VoicePreference.FRIENDLY

        ai_content = await generate_recovery_email(
            business_name=merchant_name,
            business_type=b_type,
            product_name=product_name,
            product_description=payload.product_description or f"A premium {product_name}",
            amount=amount_display,
            voice_preference=v_pref,
            customer_name=customer_name
        )

        # Send Email
        email_subject = ai_content["subject"]
        email_text = ai_content["body"] # Plain text fallback
        
        # HTML Template with AI Body
        # We replace the magic link in the body because the template has its own button
        body_content = ai_content['body'].replace(magic_link, '').strip()

        email_html = f"""
        <div style="font-family: {font_family}; max-width: 600px; margin: 0 auto; background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 8px; overflow: hidden;">
            <!-- Header -->
            <div style="background-color: {brand_color}; padding: 20px; text-align: center;">
                <h1 style="color: white; margin: 0; font-size: 24px; font-weight: bold;">{merchant_name}</h1>
            </div>

            <!-- Body -->
            <div style="padding: 30px 20px; text-align: center;">
                <h2 style="color: #333; font-size: 20px; margin-top: 0;">{email_subject}</h2>
                <p style="color: #666; font-size: 16px; line-height: 1.5; white-space: pre-wrap;">{body_content}</p>
            
            <!-- Product -->
            <div style="margin: 20px 0; padding: 15px; background-color: #f9f9f9; border-radius: 8px; display: inline-block; text-align: left;">
                <table cellpadding="0" cellspacing="0" border="0" width="100%">
                    <tr>
                        <td width="60" style="padding-right: 15px;">
                            <img src="{product_image}" alt="Product" width="60" style="border-radius: 4px;">
                        </td>
                        <td style="vertical-align: middle;">
                            <p style="margin: 0; font-weight: bold; color: #333; font-size: 14px;">{product_name}</p>
                            <p style="margin: 5px 0 0; color: {brand_color}; font-weight: bold;">{amount_display}</p>
                        </td>
                    </tr>
                </table>
            </div>

            <p style="color: #666; margin-bottom: 30px;">
                Don't worry, we've saved your cart. You can complete the payment securely using the link below.
            </p>

            <!-- CTA Button -->
            <a href="{magic_link}" style="display: inline-block; padding: 14px 30px; background-color: {brand_color}; color: white; text-decoration: none; border-radius: 50px; font-weight: bold; font-size: 16px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
                Complete Payment &rarr;
            </a>

            <p style="margin-top: 30px; font-size: 12px; color: #999;">
                Link expires in 24 hours. Secure payment powered by Tinko.
            </p>
        </div>
    </div>
    """

        sent = await send_email(
            to_email=payload.email,
            subject=email_subject,
            text=email_text,
            html=email_html,
            background=False,
            from_name=merchant_name
        )
        if not sent:
             raise Exception("Email service not configured (API Key missing?)")

        return {
            "message": "Test recovery link sent successfully.",
            "magic_link": magic_link,
            "email": payload.email,
            "gateway": payload.gateway,
        }

    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")



class SimulationPayload(BaseModel):
    amount: int
    description: str
    product_image: str | None = None
    brand_name: str | None = None
    logo_url: str | None = None
    channels: list[str] = ["email"]  # email, sms, whatsapp


@router.post("/simulate")
async def simulate_recovery(
    payload: SimulationPayload,
    user=Depends(get_current_user),
):
    """
    Sends a simulated recovery message to the logged-in user.
    """
    from app.services.email_service import send_email
    from app.services.sms_service import send_recovery_sms
    import asyncio

    results = {}
    
    # Prepare Data
    amount_fmt = f"INR {payload.amount}"
    merchant_name = payload.brand_name or "Tinko Merchant"
    product_desc = payload.description
    product_img = payload.product_image or "https://via.placeholder.com/150?text=Product"
    
    # Dummy Link
    recovery_link = "https://tinko.in/pay/demo-link"

    # 1. EMAIL
    if "email" in payload.channels:
        if not user.email:
            results["email"] = "skipped_no_email"
        else:
            link_email = f"{recovery_link}?channel=email"
            html_content = f"""
            <div style="font-family: 'Plus Jakarta Sans', Helvetica, Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 0; background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 12px; overflow: hidden;">
                <!-- Header -->
                <div style="padding: 24px; text-align: center; background-color: #f8fafc; border-bottom: 1px solid #eee;">
                    {f'<img src="{payload.logo_url}" alt="Logo" style="max-height: 40px; margin-bottom: 10px;">' if payload.logo_url else ''}
                    <h2 style="margin: 0; color: #0f172a; font-size: 20px;">Payment Failed</h2>
                </div>

                <!-- Product Section -->
                <div style="padding: 32px 24px; text-align: center;">
                    <img src="{product_img}" alt="Product" style="max-width: 120px; height: auto; border-radius: 12px; margin-bottom: 16px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);">
                    <h3 style="margin: 0 0 8px 0; color: #0f172a; font-size: 18px;">{product_desc}</h3>
                    <p style="margin: 0; color: #64748b; font-size: 16px; font-weight: 500;">{amount_fmt}</p>
                </div>

                <!-- Failure Reason -->
                <div style="background-color: #fef2f2; padding: 16px; margin: 0 24px; border-radius: 8px; border: 1px solid #fee2e2;">
                    <p style="margin: 0; color: #991b1b; font-size: 14px; text-align: center;">
                        <strong>Why it failed:</strong> Bank network timeout (Simulated)
                    </p>
                </div>

                <!-- Action -->
                <div style="padding: 32px 24px; text-align: center;">
                    <p style="margin-bottom: 24px; color: #475569; font-size: 15px; line-height: 1.5;">
                        Don't worry! Your order is saved. You can complete the payment securely below.
                    </p>
                    <a href="{link_email}" style="background-color: #2563eb; color: white; padding: 14px 32px; text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 16px; display: inline-block; box-shadow: 0 4px 6px -1px rgba(37, 99, 235, 0.2);">Retry Payment Now</a>
                </div>

                <!-- Footer -->
                <div style="padding: 24px; background-color: #f8fafc; text-align: center; font-size: 12px; color: #94a3b8; border-top: 1px solid #eee;">
                    <p style="margin: 0;">Sent by <strong>{merchant_name}</strong> via Tinko</p>
                    <p style="margin-top: 4px;">Link expires in 24 hours.</p>
                </div>
            </div>
            """

            try:
                await send_email(
                    to_email=user.email,
                    subject=f"Action Required: Complete your purchase at {merchant_name}",
                    text=f"Your payment for {product_desc} failed. Retry here: {link_email}",
                    html=html_content,
                    background=False,
                    from_name=merchant_name
                )
                results["email"] = "sent"
            except Exception as e:
                results["email"] = f"failed: {str(e)}"

    # 2. SMS / WhatsApp
    if ("sms" in payload.channels or "whatsapp" in payload.channels):
        if not user.mobile_number:
            results["sms"] = "skipped_no_mobile"
            results["whatsapp"] = "skipped_no_mobile"
        else:
            for channel in ["sms", "whatsapp"]:
                if channel in payload.channels:
                    try:
                        res = await send_recovery_sms(
                            mobile_number=user.mobile_number,
                            recovery_link=f"{recovery_link}?channel={channel}",
                            amount=amount_fmt,
                            merchant=merchant_name,
                            channel=channel
                        )
                        results[channel] = "sent" if res.get("success") else f"failed: {res.get('error')}"
                    except Exception as e:
                        results[channel] = f"failed: {str(e)}"

    return {"message": "Simulation completed", "results": results}


@router.get("/verify/{token}")
def verify_recovery_token(
    token: str,
    db: Session = Depends(get_db)
):
    """
    Validates token and prepares the payment session (Simulated/Real).
    """
    try:
        # 1. Find Recovery Attempt
        recovery = db.query(models.RecoveryAttempt).filter(models.RecoveryAttempt.token == token).first()
        
        if not recovery:
            raise HTTPException(status_code=404, detail="Invalid recovery link")
            
        if recovery.status == "used":
            raise HTTPException(status_code=400, detail="Payment link already used")
            
        if recovery.expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="Payment link expired")

        # 2. Find Transaction
        txn = db.query(models.Transaction).filter(models.Transaction.id == recovery.transaction_id).first()
        if not txn:
            raise HTTPException(status_code=404, detail="Transaction not found")

        # 3. Get Merchant Credentials (Real)
        # We need the Key ID to show the Razorpay form
        creds = db.query(models.MerchantCredentials).filter(
            models.MerchantCredentials.merchant_id == txn.org_id,
            models.MerchantCredentials.gateway == "razorpay"
        ).first()
        
        if not creds:
            # Fallback for pure simulation if no keys saved
            # raise HTTPException(status_code=500, detail="Merchant gateway configuration missing")
            key_id = "rzp_test_1DP5mmOlF5G5ag" # Default Test Key
        else:
            key_id = creds.key_id

        # 4. Create Razorpay Order (Real or Mock)
        # If we have real creds, we should try to create a real order so payment works
        order_id = f"order_{uuid.uuid4().hex[:14]}" # Dummy fallback
        
        if creds:
            try:
                from app.config.razorpay_client import get_razorpay_client
                client = get_razorpay_client(txn.org_id, db)
                order_data = {
                    "amount": txn.amount,
                    "currency": txn.currency,
                    "receipt": f"retry_{txn.transaction_ref}",
                    "notes": {"original_txn_id": txn.id, "type": "recovery"}
                }
                order = client.order.create(data=order_data)
                order_id = order['id']
            except Exception as e:
                print(f"⚠️ Failed to create real Razorpay order: {e}")
                # Fallback to dummy order ID if real creation fails (e.g. bad keys)
                pass

        # 5. Update Status
        if recovery.status == "created" or recovery.status == "sent":
            recovery.status = "opened"
            recovery.opened_at = datetime.utcnow()
            db.commit()

        return {
            "valid": True,
            "key_id": key_id,
            "order_id": order_id,
            "amount": txn.amount,
            "currency": txn.currency,
            "merchant_name": "Nykaa Fashion", # Simulated Name
            "description": txn.description,
            "customer_email": txn.customer_email,
            "customer_phone": txn.customer_phone
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Verify Error: {str(e)}")
