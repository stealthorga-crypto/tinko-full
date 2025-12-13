# 🏁 Tinko Project Completion & Engineering Audit Sheet

## 📅 Target Go-Live: 5 Days
**Owner:** Tinko Engineering Team

---

## 🛠 Phase 1: Feature Completion & functional Integrity (Days 1-2)

### 1.1 Authentication & User Access
- [ ] **Consolidate Auth Sytem**: Formalize **Auth0** as the single source of truth.
    - [ ] Update `AUTHENTICATION_FLOW.md` to reflect Auth0-only flow.
    - [ ] Deprecate/Remove `app/routers/auth.py` (Custom OTP) to avoid security confusion.
    - [ ] Verify `dashboard/auth-guard.js` correctly validates `tinko_access_token` JWTs.
- [ ] **Onboarding Flow**:
    - [ ] Test "New User" path: Login -> Redirect -> `onboarding.html`.
    - [ ] Test "Returning User" path: Login -> Redirect -> `dashboard/index.html`.
    - [ ] Verify `POST /v1/customer/profile` correctly creates Organization and User linkages.

### 1.2 Recovery Engine (The "Core")
- [ ] **Magic Link End-to-End**:
    - [ ] Create a dummy transaction via API (`POST /v1/recoveries/by_ref/...`).
    - [ ] Click the generated link (opens `pay.html`).
    - [ ] Verify `GET /v1/recoveries/verify/{token}` returns correct Merchant & Amount data.
    - [ ] **Critical**: Complete a mock payment using Razorpay Test Mode.
- [ ] **Webhooks**:
    - [ ] validate `orders/cancelled` (Shopify) webhook parsing in `connectors_shopify.py`.
    - [ ] **Security**: Ensure HMAC signature verification is active and not bypassed.

---

## 🔒 Phase 2: Security Engineering Audit (Day 3)

### 2.1 API Security
- [ ] **Broken Object Level Authorization (BOLA)**:
    - [Check]: Ensure a user cannot fetch another user's invoice by guessing variables in `GET /v1/transactions/{id}`.
    - [Action]: Audit `require_owner` dependencies in all routers.
- [ ] **JWT Validation**:
    - [Check]: Ensure `decode_jwt` in `app/security.py` verifies `exp` (expiry) and `iss` (issuer).
    - [Action]: Set strict `ALGORITHM = HS256` (or RS256 for Auth0) in env config.
- [ ] **Rate Limiting**:
    - [ ] Implement `StartLimit/Throttling` on `/v1/auth/email/send-otp` (if kept) or Auth0 login endpoints to prevent spam.

### 2.2 Frontend Security (CSP & Headers)
- [ ] **Content Security Policy (CSP)**:
    - [ ] strictly define `script-src` in `index.html`. Remove `unsafe-inline` where possible or use hashes.
    - [ ] Ensure `frame-ancestors` ('self') is set to prevent Clickjacking.
- [ ] **Data Leakage**:
    - [ ] Ensure no `API_SECRET` or `SERVICE_KEY` is exposed in frontend `.js` files. Keys in JS must be "Publishable" (e.g., Razorpay Key ID, Stripe Publishable Key).

---

## ⚡ Phase 3: Performance Engineering (Day 4)

### 3.1 APIs & Latency
- [ ] **Database Indexing**:
    - [ ] Add indexes on `ResponseAttempt.token` (Critical for fast link loading).
    - [ ] Add indexes on `Transaction.transaction_ref`.
- [ ] **N+1 Query Detection**:
    - [ ] Audit `smart_router.py` to ensure it doesn't trigger lazy loads for Organization credentials repeatedly.

### 3.2 Frontend Performance (Core Web Vitals)
- [ ] **LCP (Largest Contentful Paint)**:
    - [ ] Optimize the main Hero image/animation on `index.html`.
    - [ ] Defer loading of non-critical JS (Auth0 SDK, Phosphor Icons).
- [ ] **CLS (Cumulative Layout Shift)**:
    - [ ] Add explicit `width` and `height` to the Tinko Logo and Hero images to prevent layout jumps.

---

## 🚀 Phase 4: Production Readiness (Day 5)

### 4.1 Infrastructure
- [ ] **Environment Variables**:
    - [ ] Create `production` vs `development` `.env` files.
    - [ ] Rotate all generic secrets (`JWT_SECRET`, `ADMIN_PASSWORD`).
- [ ] **Logging & Monitoring**:
    - [ ] Set up Sentry (or similar) for backend error tracking.
    - [ ] Ensure `logger.info` is used for key business events (Payment Success, Login).

### 4.2 Disaster Recovery
- [ ] **Database Backups**: Enable auto-backups on the Neon/Postgres provider.
- [ ] **"Kill Switch"**: Document how to disable the Recovery Engine if a payment gateway goes down.

---

**Signed Off By:** ____________________ (CTO / Lead Engineer)
**Date:** ____________________
