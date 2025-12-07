# Implementation Plan - Dual-Persona AI Engine

## Strategic Value
This feature transforms Tinko from a "utility" (sending links) to a "product" (intelligent recovery agent).
-   **Differentiation:** "Witty" mode (Zomato-style) is a unique selling point in a boring market.
-   **Engagement:** The "Live Preview" during onboarding creates an immediate "Aha!" moment.
-   **Retention:** Personalized communication increases recovery rates.

## Safety & Stability Analysis
**Will this disrupt the product?**
No, because we have designed it with **Safety-First Architecture**:

1.  **Fallback Mechanism:**
    -   If OpenAI fails, times out, or returns bad JSON, we instantly revert to a hardcoded "Friendly" template.
    -   The core function `generate_recovery_email` wraps the LLM call in a `try/except` block that guarantees a return value.

2.  **Latency Control:**
    -   We use `gpt-4o-mini` for the preview, which is extremely fast (<1s).
    -   The actual email sending will be processed asynchronously (background task), so it won't slow down the webhook response time.

3.  **Guardrails:**
    -   The System Prompts explicitly forbid "marketing cringe" and enforce a specific structure.
    -   We use `response_format={"type": "json_object"}` to ensure machine-readable output.

## Implementation Steps
1.  **Schemas:** Define `MerchantProfile` with `voice_preference`.
2.  **Prompts:** Create `prompts.py` with `SYSTEM_PROMPT_FRIENDLY` and `SYSTEM_PROMPT_WITTY`.
3.  **Service:** Build `recovery_generator.py` with `AsyncOpenAI` client.
4.  **API:** Expose `/onboarding/preview` for the frontend.

## User Experience
-   **Onboarding:** User types "We sell gym memberships" -> Selects "Witty" -> Sees "Your biceps miss you" immediately.
-   **Production:** Failed payment webhook -> Tinko checks profile -> Generates email -> Sends via SendGrid/SMTP.
