# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load ENV
load_dotenv()

# Routers
from app.routers import (
    health,
    auth,
    customer_api,
    payments,
    db_fix,
    payments_razorpay,
    stripe_payments,
    razorpay_webhooks,
    webhooks_stripe,
    recoveries,
    recovery_links,
    retry,
    retry_policies,
    events,
    analytics,
    schedule,
    recon,
    maintenance,
    profile,
    classifier,
    dev,
    admin_db,
    early_access,
    onboarding,
    onboarding_credentials,
    onboarding_finish,
    gateways,
    pay,
    razorpay_oauth,
    recoveries_test,
    branding,
    demo,
)

from fastapi.staticfiles import StaticFiles


# ---------------------------------------------------------
# APP INIT
# ---------------------------------------------------------
app = FastAPI(
    title="Tinko Backend API",
    version="1.0.0",
)

# ---------------------------------------------------------
# CORS
# ---------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://tinko.in",
        "https://www.tinko.in",
        "http://localhost:3000",
        "http://127.0.0.1:5500",
        "http://localhost:8000", 
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def debug_logging_middleware(request, call_next):
    print(f"📡 REQUEST: {request.method} {request.url}")
    print(f"   Origin: {request.headers.get('origin')}")
    # print(f"   Auth: {request.headers.get('authorization')}") # Careful with secrets
    
    try:
        response = await call_next(request)
        print(f"✅ RESPONSE: {response.status_code}")
        return response
    except Exception as e:
        print(f"❌ MIDDLEWARE ERROR: {e}")
        raise e

# ---------------------------------------------------------
# STATIC FILES
# ---------------------------------------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")

# ---------------------------------------------------------
# ROUTERS — NO DUPLICATES, CLEAN MOUNTING
# ---------------------------------------------------------

# Health
app.include_router(health.router, prefix="/health", tags=["Health"])

# Auth
app.include_router(auth.router, prefix="/v1/auth", tags=["Auth"])

# Customer API
app.include_router(customer_api.router, prefix="/v1/customer", tags=["Customer"])


# PAYMENTS
app.include_router(payments.router, prefix="/v1/payments", tags=["Payments"])
app.include_router(payments_razorpay.router,
                   prefix="/v1/payments/razorpay",
                   tags=["Razorpay Payments"])
app.include_router(stripe_payments.router,
                   prefix="/v1/payments/stripe",
                   tags=["Stripe Payments"])

# WEBHOOKS
app.include_router(razorpay_webhooks.router,
                   prefix="/v1/webhooks/razorpay",
                   tags=["Razorpay Webhooks"])
app.include_router(webhooks_stripe.router,
                   prefix="/v1/webhooks/stripe",
                   tags=["Stripe Webhooks"])


# RECOVERY ENGINE
app.include_router(recoveries.router, prefix="/v1/recoveries", tags=["Recoveries"])
app.include_router(recovery_links.router, prefix="/v1/recovery-links", tags=["Recovery Links"])

# RETRY ENGINE
app.include_router(retry.router, prefix="/v1/retry", tags=["Retry"])
app.include_router(retry_policies.router,
                   prefix="/v1/retry/policies",
                   tags=["Retry Policies"])

# EVENTS
app.include_router(events.router, prefix="/v1/events", tags=["Events"])

# ANALYTICS
app.include_router(analytics.router, prefix="/v1/analytics", tags=["Analytics"])

# SCHEDULE
app.include_router(schedule.router, prefix="/v1/schedule", tags=["Schedule"])

# RECON
app.include_router(recon.router, prefix="/v1/recon", tags=["Reconciliation"])

# MAINTENANCE
app.include_router(maintenance.router, prefix="/v1/maintenance", tags=["Maintenance"])

# PROFILE
app.include_router(profile.router, prefix="/v1/profile", tags=["Profile"])

# CLASSIFIER
app.include_router(classifier.router, prefix="/v1/classify", tags=["Classifier"])

# DEV TOOLS
app.include_router(dev.router, prefix="/_dev", tags=["Developer Tools"])
app.include_router(db_fix.router, prefix="/_admin", tags=["Admin DB Fix"])

# ADMIN DB
app.include_router(admin_db.router, prefix="/admin/db", tags=["Admin DB"])

# EARLY ACCESS
app.include_router(early_access.router, prefix="/v1/early-access", tags=["Early Access"])

# ONBOARDING
app.include_router(onboarding.router, prefix="/v1/onboarding", tags=["Onboarding"])
app.include_router(onboarding_credentials.router, prefix="/v1/onboarding", tags=["Onboarding"])
app.include_router(onboarding_finish.router, prefix="/v1/onboarding", tags=["Onboarding"])

# GATEWAYS
app.include_router(gateways.router, prefix="/v1/gateways", tags=["Gateways"])

# PAYMENT PAGES (Magic Links)
app.include_router(pay.router, prefix="/pay", tags=["Payment Pages"])

# Razorpay OAuth
app.include_router(razorpay_oauth.router, prefix="/v1/razorpay", tags=["Razorpay OAuth"])

# Test Magic Link Route
app.include_router(recoveries_test.router, prefix="/v1/recoveries", tags=["Recoveries Test"])

# Branding
# Branding
app.include_router(branding.router, prefix="/v1/organization/branding", tags=["Branding"])

# Support
from app.routers import support
app.include_router(support.router, prefix="/v1/support", tags=["Support"])

# Demo
app.include_router(demo.router, prefix="/v1/demo", tags=["Demo"])

# Connectors
from app.routers import connectors_shopify
app.include_router(connectors_shopify.router, prefix="/v1/connectors", tags=["Connectors"])


# ---------------------------------------------------------
# ROOT
# ---------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Tinko Backend is running"}
