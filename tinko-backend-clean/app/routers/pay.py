from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.deps import get_db
from app import models
from app.services.smart_router import smart_router
import os
import stripe

router = APIRouter()

@router.get("/pay/retry/{token}", response_class=HTMLResponse)
def recovery_page(token: str, db: Session = Depends(get_db)):
    # 1. Validate Token
    attempt = db.query(models.RecoveryAttempt).filter(models.RecoveryAttempt.token == token).first()
    if not attempt:
        return "<h1>Invalid or Expired Link</h1>"
        
    txn = attempt.transaction
    if not txn:
        return "<h1>Transaction Not Found</h1>"
        
    org = txn.organization
    
    # 2. Smart Routing Logic
    # Determine which gateway to use based on attempt count & config
    gateway_config = smart_router.select_gateway(org, attempt_count=attempt.attempt_count)
    
    if not gateway_config:
        return "<h1>Payment Configuration Error: No active gateway found.</h1>"
        
    provider = gateway_config["provider"]
    creds = gateway_config["creds"]
    
    # 3. Prepare Data
    merchant_name = org.name if org else "Merchant"
    amount = txn.amount / 100 # Assuming cents/paise
    currency = txn.currency.upper()
    
    customer_email = txn.customer_email or ""
    customer_phone = txn.customer_phone or ""
    
    # 4. Render HTML Dynamic Template
    
    # Common Head
    html_head = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Pay {merchant_name}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f9fafb; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }}
            .card {{ background: white; padding: 2rem; border-radius: 1rem; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); width: 100%; max-width: 400px; text-align: center; }}
            .amount {{ font-size: 2.5rem; font-weight: 800; color: #111827; margin: 1rem 0; }}
            .merchant {{ color: #6b7280; font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.05em; }}
            .btn {{ background: #0F172A; color: white; border: none; padding: 1rem; width: 100%; border-radius: 0.5rem; font-size: 1rem; font-weight: 600; cursor: pointer; margin-top: 1rem; transition: background 0.2s; }}
            .btn:hover {{ background: #334155; }}
            .razorpay-btn {{ background: #3395FF; }} /* Razorpay Blueish */
            .stripe-btn {{ background: #635BFF; }} /* Stripe Purple */
            .error {{ color: red; font-size: 0.8rem; margin-top: 10px; }}
            .secure-badge {{ margin-top: 20px; font-size: 0.75rem; color: #9CA3AF; display: flex; align-items: center; justify-content: center; gap: 5px; }}
        </style>
    """
    
    # Gateway Specific Scripts
    if provider == "razorpay":
        html_head += '<script src="https://checkout.razorpay.com/v1/checkout.js"></script>'
    elif provider == "stripe":
        html_head += '<script src="https://js.stripe.com/v3/"></script>'
        
    html_head += "</head><body>"
    
    # Body Content
    html_body = f"""
        <div class="card">
            <div class="merchant">Paying {merchant_name}</div>
            <div class="amount">{currency} {amount:.2f}</div>
            <p style="color: #374151; font-size: 0.9rem;">Complete your secure payment via <strong>{provider.title()}</strong>.</p>
            
            <button id="pay-btn" class="btn {provider}-btn">Pay Now</button>
            <div id="error-msg" class="error"></div>
            
            <div class="secure-badge">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                Secured by Tinko & {provider.title()}
            </div>
        </div>
    """
    
    # Script Logic
    html_script = "<script>"
    
    if provider == "razorpay":
        key_id = creds.get('key_id', 'rzp_test_missing')
        html_script += f"""
            document.getElementById('pay-btn').onclick = function(e){{
                var options = {{
                    "key": "{key_id}",
                    "amount": "{int(txn.amount)}", 
                    "currency": "{currency}",
                    "name": "{merchant_name}",
                    "description": "Recovery #{attempt.id}",
                    "image": "{org.logo_url or 'https://tinko.in/logo.png'}",
                    "order_id": "{txn.gateway_order_id or ''}", 
                    "handler": function (response){{
                        window.location.href = "/pay/success?id={txn.id}&provider=razorpay&ref=" + response.razorpay_payment_id;
                    }},
                    "prefill": {{
                        "email": "{customer_email}",
                        "contact": "{customer_phone}"
                    }},
                    "theme": {{ "color": "#3395FF" }}
                }};
                var rzp1 = new Razorpay(options);
                rzp1.open();
                e.preventDefault();
            }}
        """
        
    elif provider == "stripe":
        publishable_key = creds.get('publishable_key', 'pk_test_missing')
        secret_key = creds.get('secret_key')
        
        # Initialize Stripe Session (Server-Side)
        session_id = None
        if secret_key:
             try:
                 stripe.api_key = secret_key
                 
                 # Create Checkout Session
                 checkout_session = stripe.checkout.Session.create(
                    payment_method_types=['card'],
                    line_items=[{
                        'price_data': {
                            'currency': currency.lower(),
                            'product_data': {
                                'name': f"Payment to {merchant_name}",
                                'description': f"Recovery for {txn.transaction_ref}",
                            },
                            'unit_amount': int(txn.amount), # Amount in smallest unit
                        },
                        'quantity': 1,
                    }],
                    mode='payment',
                    success_url=f"https://tinko.in/pay/success?id={txn.id}&provider=stripe",
                    cancel_url=f"https://tinko.in/pay/retry/{token}",
                    client_reference_id=str(txn.id),
                    customer_email=customer_email if customer_email else None,
                 )
                 session_id = checkout_session.id
             except Exception as e:
                 print(f"Stripe Session Creation Failed: {e}")
        
        html_script += f"""
            var stripe = Stripe('{publishable_key}');
            
            document.getElementById('pay-btn').onclick = function(e){{
                var sessionId = "{session_id or ''}";
                
                if (sessionId) {{
                     stripe.redirectToCheckout({{ sessionId: sessionId }});
                }} else {{
                     alert("Stripe configuration error: Could not create checkout session.");
                }}
            }}
        """

    html_script += "</script></body></html>"
    
    return html_head + html_body + html_script
