import hashlib
import hmac
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.client import Client
from app.models.conversation import Conversation, ConversationStatus
from app.models.message import Message, MessageDirection, MessageType, TranscriptionStatus
from app.services.conversation_manager import resolve_conversation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/webhook", tags=["webhook"])


def verify_signature(payload: bytes, signature: str) -> bool:
    """Verify the X-Hub-Signature-256 header from Meta."""
    if not settings.WHATSAPP_APP_SECRET:
        return True  # Skip verification in dev if no secret configured
    expected = hmac.new(
        settings.WHATSAPP_APP_SECRET.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)


@router.get("")
async def verify_webhook(
    mode: str = None,
    challenge: str = None,
    verify_token: str = None,
):
    """WhatsApp webhook verification (hub.challenge)."""
    # Meta sends these as hub.mode, hub.challenge, hub.verify_token
    # FastAPI maps query params with dots via alias or we handle manually
    if mode == "subscribe" and verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification failed")


@router.get("/verify")
async def verify_webhook_alt(request: Request):
    """Alternative verification endpoint handling hub.* query params."""
    params = request.query_params
    mode = params.get("hub.mode")
    challenge = params.get("hub.challenge")
    token = params.get("hub.verify_token")
    if mode == "subscribe" and token == settings.WHATSAPP_VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification failed")


@router.post("")
async def receive_webhook(
    request: Request,
    db: AsyncSession = Depends(get_db),
    x_hub_signature_256: str = Header(None),
):
    """Receive incoming/outgoing WhatsApp messages via Meta Cloud API webhook."""
    body = await request.body()

    # Verify signature
    if x_hub_signature_256 and not verify_signature(body, x_hub_signature_256):
        raise HTTPException(status_code=403, detail="Invalid signature")

    payload = await request.json()

    try:
        await _process_webhook_payload(payload, db)
    except Exception as e:
        logger.exception(f"Error processing webhook: {e}")
        # Still return 200 to prevent WhatsApp retries
    return {"status": "ok"}


async def _process_webhook_payload(payload: dict, db: AsyncSession):
    """Parse and process the webhook payload from Meta Cloud API."""
    entry = payload.get("entry", [])
    for ent in entry:
        changes = ent.get("changes", [])
        for change in changes:
            value = change.get("value", {})
            if "messages" in value:
                for msg in value["messages"]:
                    await _handle_inbound_message(msg, value, db)
            if "statuses" in value:
                # Message status updates (sent, delivered, read) - log only
                pass


async def _handle_inbound_message(msg: dict, value: dict, db: AsyncSession):
    """Process a single inbound WhatsApp message."""
    wa_message_id = msg.get("id")
    phone = msg.get("from")
    msg_timestamp = msg.get("timestamp")
    msg_type_raw = msg.get("type", "text")

    # Deduplicate by wa_message_id
    existing = await db.execute(
        select(Message).where(Message.wa_message_id == wa_message_id)
    )
    if existing.scalar_one_or_none():
        return

    # Map message type
    type_map = {
        "text": MessageType.text,
        "audio": MessageType.voice,
        "image": MessageType.image,
        "document": MessageType.document,
    }
    message_type = type_map.get(msg_type_raw, MessageType.text)

    # Extract body/media
    body = None
    media_url = None
    if msg_type_raw == "text":
        body = msg.get("text", {}).get("body")
    elif msg_type_raw == "audio":
        media_url = msg.get("audio", {}).get("id")  # Media ID, resolved later
    elif msg_type_raw == "image":
        media_url = msg.get("image", {}).get("id")
    elif msg_type_raw == "document":
        media_url = msg.get("document", {}).get("id")

    # Extract contact name from value
    contacts = value.get("contacts", [])
    display_name = None
    if contacts:
        profile = contacts[0].get("profile", {})
        display_name = profile.get("name")

    # Upsert client
    result = await db.execute(select(Client).where(Client.phone_number == phone))
    client = result.scalar_one_or_none()
    if client is None:
        client = Client(
            phone_number=phone,
            display_name=display_name,
        )
        db.add(client)
        await db.flush()
    elif display_name and not client.display_name:
        client.display_name = display_name

    # Update last contact time
    ts = datetime.fromtimestamp(int(msg_timestamp), tz=timezone.utc)
    client.last_contact_at = ts

    # Resolve conversation (find active or create new)
    conversation = await resolve_conversation(db, client.id, ts)

    # Determine transcription status for voice messages
    transcription_status = None
    if message_type == MessageType.voice:
        transcription_status = TranscriptionStatus.pending

    # Create message record
    message = Message(
        conversation_id=conversation.id,
        client_id=client.id,
        wa_message_id=wa_message_id,
        direction=MessageDirection.inbound,
        message_type=message_type,
        body=body,
        media_url=media_url,
        transcription_status=transcription_status,
        timestamp=ts,
    )
    db.add(message)

    # Update conversation counters
    conversation.last_message_at = ts
    conversation.message_count += 1

    await db.flush()

    # Queue async tasks
    if message_type == MessageType.voice and media_url:
        from app.workers.tasks import transcribe_voice_message
        transcribe_voice_message.delay(str(message.id), media_url)

    # Broadcast via WebSocket
    from app.api.websocket import manager
    await manager.broadcast({
        "event": "new_message",
        "data": {
            "message_id": str(message.id),
            "conversation_id": str(conversation.id),
            "client_id": str(client.id),
            "client_name": client.display_name or client.phone_number,
            "direction": message.direction.value,
            "message_type": message.message_type.value,
            "body": body,
            "timestamp": ts.isoformat(),
        },
    })
