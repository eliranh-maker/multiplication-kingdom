import json
import logging
from datetime import date, timedelta, timezone, datetime

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an AI assistant for an Israeli accounting firm. Analyze the following WhatsApp conversation between a client and the firm. Respond in Hebrew.

Extract the following in valid JSON format:
{
  "summary": "exactly 2 sentences summarizing the conversation (Hebrew)",
  "sentiment": "one of: positive, neutral, negative, urgent",
  "category": "one of: VAT, Salary, Capital Statement, Tax Advance, Annual Report, Invoice, General Inquiry, Complaint, Other",
  "action_items": [
    {
      "title": "task description (Hebrew)",
      "priority": "one of: low, medium, high, urgent",
      "suggested_due_days": number (days from now)
    }
  ]
}

Rules:
- Summary must be exactly 2 sentences in Hebrew
- Choose the most fitting category
- Extract ALL actionable items mentioned by the client
- Priority should reflect urgency and business impact
- suggested_due_days: 1-3 for urgent, 7 for high, 14 for medium, 30 for low
- If no action items, return empty array
- Return ONLY valid JSON, no markdown or extra text"""


async def analyze_conversation(messages: list[dict]) -> dict:
    """Analyze a conversation using GPT-4o and return structured analysis."""
    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    # Format messages for the prompt
    formatted = []
    for msg in messages:
        direction = "לקוח" if msg["direction"] == "inbound" else "משרד"
        content = msg.get("body") or msg.get("transcription") or "[מדיה]"
        formatted.append(f"[{direction}]: {content}")

    conversation_text = "\n".join(formatted)

    response = await client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": conversation_text},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
        max_tokens=1000,
    )

    raw_response = response.choices[0].message.content
    try:
        result = json.loads(raw_response)
    except json.JSONDecodeError:
        logger.error(f"Failed to parse AI response: {raw_response}")
        result = {
            "summary": "שגיאה בניתוח השיחה",
            "sentiment": "neutral",
            "category": "Other",
            "action_items": [],
        }

    return result
