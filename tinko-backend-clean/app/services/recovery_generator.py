import os
import json
import logging
from typing import Optional
from openai import AsyncOpenAI
from app.core.prompts import SYSTEM_PROMPT_FRIENDLY, SYSTEM_PROMPT_WITTY
from app.schemas_pkg.merchant import VoicePreference, BusinessType

# Initialize logger
logger = logging.getLogger(__name__)

# Initialize OpenAI Client
# Ensure OPENAI_API_KEY is set in your environment variables
api_key = os.getenv("OPENAI_API_KEY")
aclient = AsyncOpenAI(api_key=api_key) if api_key else None

async def generate_recovery_email(
    business_name: str,
    business_type: BusinessType,
    product_description: str,
    voice_preference: VoicePreference,
    amount: str = "$50.00",
    product_name: str = "Premium Plan",
    customer_name: str = "Customer"
) -> dict:
    """
    Generates a recovery email using OpenAI's LLM.
    Returns a dict with 'subject' and 'body'.
    """
    
    # Check if client is available
    if not aclient:
        logger.warning("OpenAI API Key missing. Using fallback.")
        return _get_fallback_template(business_name, amount)
    
    # Select System Prompt
    if voice_preference == VoicePreference.WITTY:
        system_prompt_template = SYSTEM_PROMPT_WITTY
    else:
        system_prompt_template = SYSTEM_PROMPT_FRIENDLY

    # Fill Template
    system_prompt = system_prompt_template.format(
        business_name=business_name,
        amount=amount,
        product_name=product_name,
        product_description=product_description,
        business_type=business_type.value,
        customer_name=customer_name
    )

    user_prompt = "Generate the recovery email now. Return ONLY valid JSON with keys 'subject' and 'body'."

    try:
        response = await aclient.chat.completions.create(
            model="gpt-4o-mini", # Fast, cheap model for previews
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.7,
            max_tokens=300
        )

        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from LLM")

        return json.loads(content)

    except Exception as e:
        logger.error(f"LLM Generation Failed: {e}")
        return _get_fallback_template(business_name, amount)

def _get_fallback_template(business_name: str, amount: str) -> dict:
    """
    Safe fallback if LLM fails.
    """
    return {
        "subject": f"Action Required: Payment for {business_name}",
        "body": f"Hi there,\n\nWe noticed a payment of {amount} failed recently. No worries, it happens! You can retry here: [Link]\n\nBest,\n{business_name}"
    }
