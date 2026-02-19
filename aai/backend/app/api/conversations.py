import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.auth import get_current_user
from app.database import get_db
from app.models.client import Client
from app.models.conversation import Conversation, ConversationStatus, Sentiment
from app.models.message import Message
from app.models.user import User

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


class MessageOut(BaseModel):
    id: uuid.UUID
    direction: str
    message_type: str
    body: str | None
    transcription: str | None
    timestamp: datetime

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: uuid.UUID
    client_id: uuid.UUID
    client_name: str | None = None
    client_phone: str | None = None
    status: str
    started_at: datetime
    last_message_at: datetime
    summary: str | None
    sentiment: str | None
    category: str | None
    message_count: int

    model_config = {"from_attributes": True}


class ConversationDetail(ConversationOut):
    messages: list[MessageOut] = []


class PaginatedConversations(BaseModel):
    items: list[ConversationOut]
    total: int
    page: int
    page_size: int


@router.get("", response_model=PaginatedConversations)
async def list_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: ConversationStatus | None = None,
    sentiment: Sentiment | None = None,
    category: str | None = None,
    assigned_user_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Conversation).join(Client)

    if status:
        query = query.where(Conversation.status == status)
    if sentiment:
        query = query.where(Conversation.sentiment == sentiment)
    if category:
        query = query.where(Conversation.category == category)
    if assigned_user_id:
        query = query.where(Client.assigned_user_id == assigned_user_id)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Paginate
    query = query.order_by(Conversation.last_message_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    query = query.options(selectinload(Conversation.client))

    result = await db.execute(query)
    conversations = result.scalars().all()

    items = []
    for conv in conversations:
        items.append(ConversationOut(
            id=conv.id,
            client_id=conv.client_id,
            client_name=conv.client.display_name or conv.client.company_name,
            client_phone=conv.client.phone_number,
            status=conv.status.value,
            started_at=conv.started_at,
            last_message_at=conv.last_message_at,
            summary=conv.summary,
            sentiment=conv.sentiment.value if conv.sentiment else None,
            category=conv.category,
            message_count=conv.message_count,
        ))

    return PaginatedConversations(items=items, total=total, page=page, page_size=page_size)


@router.get("/active", response_model=list[ConversationOut])
async def active_conversations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Conversation)
        .where(Conversation.status == ConversationStatus.active)
        .options(selectinload(Conversation.client))
        .order_by(Conversation.last_message_at.desc())
        .limit(50)
    )
    result = await db.execute(query)
    conversations = result.scalars().all()
    return [
        ConversationOut(
            id=c.id,
            client_id=c.client_id,
            client_name=c.client.display_name or c.client.company_name,
            client_phone=c.client.phone_number,
            status=c.status.value,
            started_at=c.started_at,
            last_message_at=c.last_message_at,
            summary=c.summary,
            sentiment=c.sentiment.value if c.sentiment else None,
            category=c.category,
            message_count=c.message_count,
        )
        for c in conversations
    ]


@router.get("/risk", response_model=list[ConversationOut])
async def risk_conversations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Risk radar - conversations with negative/urgent sentiment or unresponded."""
    query = (
        select(Conversation)
        .where(
            Conversation.sentiment.in_([Sentiment.negative, Sentiment.urgent])
        )
        .options(selectinload(Conversation.client))
        .order_by(Conversation.last_message_at.desc())
        .limit(50)
    )
    result = await db.execute(query)
    conversations = result.scalars().all()
    return [
        ConversationOut(
            id=c.id,
            client_id=c.client_id,
            client_name=c.client.display_name or c.client.company_name,
            client_phone=c.client.phone_number,
            status=c.status.value,
            started_at=c.started_at,
            last_message_at=c.last_message_at,
            summary=c.summary,
            sentiment=c.sentiment.value if c.sentiment else None,
            category=c.category,
            message_count=c.message_count,
        )
        for c in conversations
    ]


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .options(
            selectinload(Conversation.client),
            selectinload(Conversation.messages),
        )
    )
    result = await db.execute(query)
    conv = result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return ConversationDetail(
        id=conv.id,
        client_id=conv.client_id,
        client_name=conv.client.display_name or conv.client.company_name,
        client_phone=conv.client.phone_number,
        status=conv.status.value,
        started_at=conv.started_at,
        last_message_at=conv.last_message_at,
        summary=conv.summary,
        sentiment=conv.sentiment.value if conv.sentiment else None,
        category=conv.category,
        message_count=conv.message_count,
        messages=[
            MessageOut(
                id=m.id,
                direction=m.direction.value,
                message_type=m.message_type.value,
                body=m.body,
                transcription=m.transcription,
                timestamp=m.timestamp,
            )
            for m in conv.messages
        ],
    )
