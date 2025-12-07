# Task: Implement AI Recovery Engine

## Status
- [ ] Create Merchant Profile Schema (`merchant.py`) <!-- id: 0 -->
- [ ] Define System Prompts (`prompts.py`) <!-- id: 1 -->
- [ ] Implement Recovery Generator Service (`recovery_generator.py`) <!-- id: 2 -->
- [ ] Add Preview Endpoint (`onboarding.py`) <!-- id: 3 -->
- [ ] Verify OpenAI Dependency <!-- id: 4 -->
- [ ] Test Preview Endpoint <!-- id: 5 -->

## Context
The user wants to add a "Dual-Persona" AI engine to generate recovery emails. This involves:
1.  **Data Models:** Storing voice preference (Friendly vs Witty) and business context.
2.  **Prompts:** Carefully engineered prompts to avoid "cringe" and ensure reliability.
3.  **Service:** Async OpenAI integration with JSON enforcement and fallbacks.
4.  **API:** A real-time preview endpoint for the onboarding flow.

## Risks & Mitigation
-   **Risk:** LLM Hallucination or "Cringe".
    -   **Mitigation:** Strict system prompts, "Safe Mode" fallback, and user review (future).
-   **Risk:** Latency.
    -   **Mitigation:** Async execution, fast models (gpt-4o-mini) for preview.
-   **Risk:** Dependency Failure.
    -   **Mitigation:** `_get_fallback_template` ensures emails always go out even if OpenAI is down.
