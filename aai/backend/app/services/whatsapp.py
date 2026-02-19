import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

META_GRAPH_URL = "https://graph.facebook.com/v18.0"


async def download_media(media_id: str) -> bytes:
    """Download media file from WhatsApp Media API."""
    async with httpx.AsyncClient() as client:
        # First, get the media URL
        resp = await client.get(
            f"{META_GRAPH_URL}/{media_id}",
            headers={"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"},
        )
        resp.raise_for_status()
        media_url = resp.json().get("url")

        # Then download the actual file
        resp = await client.get(
            media_url,
            headers={"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"},
        )
        resp.raise_for_status()
        return resp.content


async def send_message(to: str, text: str) -> dict:
    """Send a text message via WhatsApp Cloud API."""
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{META_GRAPH_URL}/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages",
            headers={
                "Authorization": f"Bearer {settings.WHATSAPP_TOKEN}",
                "Content-Type": "application/json",
            },
            json={
                "messaging_product": "whatsapp",
                "to": to,
                "type": "text",
                "text": {"body": text},
            },
        )
        resp.raise_for_status()
        return resp.json()
