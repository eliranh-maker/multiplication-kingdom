import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.conversation import Conversation, ConversationStatus


async def resolve_conversation(
    db: AsyncSession,
    client_id: uuid.UUID,
    message_time: datetime,
) -> Conversation:
    """Find an active conversation for this client within the time window, or create a new one."""
    window = timedelta(hours=settings.CONVERSATION_WINDOW_HOURS)
    cutoff = message_time - window

    result = await db.execute(
        select(Conversation)
        .where(
            Conversation.client_id == client_id,
            Conversation.status == ConversationStatus.active,
            Conversation.last_message_at >= cutoff,
        )
        .order_by(Conversation.last_message_at.desc())
        .limit(1)
    )
    conversation = result.scalar_one_or_none()

    if conversation is None:
        conversation = Conversation(
            client_id=client_id,
            started_at=message_time,
            last_message_at=message_time,
        )
        db.add(conversation)
        await db.flush()

    return conversation
