import asyncio
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.config import settings
from app.models.conversation import Conversation, ConversationStatus, Sentiment
from app.models.message import Message, TranscriptionStatus
from app.models.task import Task, TaskPriority
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)

# Create a separate engine for Celery workers
_engine = create_async_engine(settings.DATABASE_URL, pool_size=5)
_session_factory = async_sessionmaker(_engine, class_=AsyncSession, expire_on_commit=False)


def _run_async(coro):
    """Run async code from sync Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="app.workers.tasks.transcribe_voice_message")
def transcribe_voice_message(message_id: str, media_id: str):
    """Download and transcribe a voice message using Whisper."""
    _run_async(_transcribe_voice_message(message_id, media_id))


async def _transcribe_voice_message(message_id: str, media_id: str):
    from app.services.whatsapp import download_media
    from app.services.transcriber import transcribe_audio

    async with _session_factory() as session:
        try:
            # Download media
            audio_data = await download_media(media_id)

            # Transcribe
            transcription = await transcribe_audio(audio_data)

            # Update message
            result = await session.execute(
                select(Message).where(Message.id == message_id)
            )
            message = result.scalar_one_or_none()
            if message:
                message.transcription = transcription
                message.transcription_status = TranscriptionStatus.done
                await session.commit()
                logger.info(f"Transcribed message {message_id}")

        except Exception as e:
            logger.exception(f"Failed to transcribe message {message_id}: {e}")
            result = await session.execute(
                select(Message).where(Message.id == message_id)
            )
            message = result.scalar_one_or_none()
            if message:
                message.transcription_status = TranscriptionStatus.failed
                await session.commit()


@celery_app.task(name="app.workers.tasks.close_stale_conversations")
def close_stale_conversations():
    """Periodic task: close conversations with >1 hour of silence and trigger AI analysis."""
    _run_async(_close_stale_conversations())


async def _close_stale_conversations():
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=settings.CONVERSATION_CLOSE_AFTER_MINUTES)

    async with _session_factory() as session:
        result = await session.execute(
            select(Conversation).where(
                Conversation.status == ConversationStatus.active,
                Conversation.last_message_at < cutoff,
            )
        )
        conversations = result.scalars().all()

        for conv in conversations:
            conv.status = ConversationStatus.closed
            conv.closed_at = datetime.now(timezone.utc)
            await session.flush()

            # Queue AI analysis
            analyze_conversation_task.delay(str(conv.id))

        await session.commit()
        if conversations:
            logger.info(f"Closed {len(conversations)} stale conversations")


@celery_app.task(name="app.workers.tasks.analyze_conversation_task")
def analyze_conversation_task(conversation_id: str):
    """Analyze a closed conversation using GPT-4o."""
    _run_async(_analyze_conversation(conversation_id))


async def _analyze_conversation(conversation_id: str):
    from app.services.ai_processor import analyze_conversation

    async with _session_factory() as session:
        try:
            # Load conversation and messages
            result = await session.execute(
                select(Conversation).where(Conversation.id == conversation_id)
            )
            conv = result.scalar_one_or_none()
            if not conv:
                return

            msg_result = await session.execute(
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.timestamp)
            )
            messages = msg_result.scalars().all()

            if not messages:
                return

            # Prepare messages for analysis
            msg_dicts = [
                {
                    "direction": m.direction.value,
                    "body": m.body,
                    "transcription": m.transcription,
                }
                for m in messages
            ]

            # Run AI analysis
            analysis = await analyze_conversation(msg_dicts)

            # Update conversation
            conv.summary = analysis.get("summary")
            sentiment_value = analysis.get("sentiment", "neutral")
            try:
                conv.sentiment = Sentiment(sentiment_value)
            except ValueError:
                conv.sentiment = Sentiment.neutral
            conv.category = analysis.get("category")
            conv.ai_raw_response = analysis
            conv.status = ConversationStatus.analyzed

            # Create tasks from action items
            for item in analysis.get("action_items", []):
                priority_value = item.get("priority", "medium")
                try:
                    priority = TaskPriority(priority_value)
                except ValueError:
                    priority = TaskPriority.medium

                due_days = item.get("suggested_due_days", 7)
                from datetime import date
                due_date = date.today() + timedelta(days=due_days)

                task = Task(
                    conversation_id=conv.id,
                    client_id=conv.client_id,
                    title=item.get("title", ""),
                    category=conv.category,
                    priority=priority,
                    due_date=due_date,
                )

                # Auto-assign to the client's assigned user if exists
                from app.models.client import Client
                client_result = await session.execute(
                    select(Client).where(Client.id == conv.client_id)
                )
                client = client_result.scalar_one_or_none()
                if client and client.assigned_user_id:
                    task.assigned_user_id = client.assigned_user_id

                session.add(task)

            # Update client risk score for negative/urgent sentiment
            if conv.sentiment in (Sentiment.negative, Sentiment.urgent):
                client_result = await session.execute(
                    select(Client).where(Client.id == conv.client_id)
                )
                client = client_result.scalar_one_or_none()
                if client:
                    increment = 20 if conv.sentiment == Sentiment.urgent else 10
                    client.risk_score = min(100, client.risk_score + increment)

            await session.commit()
            logger.info(f"Analyzed conversation {conversation_id}: {conv.sentiment}")

        except Exception as e:
            logger.exception(f"Failed to analyze conversation {conversation_id}: {e}")
