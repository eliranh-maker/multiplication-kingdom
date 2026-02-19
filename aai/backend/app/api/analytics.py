from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user
from app.database import get_db
from app.models.conversation import Conversation, ConversationStatus, Sentiment
from app.models.message import Message
from app.models.task import Task, TaskStatus
from app.models.client import Client
from app.models.user import User

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


class OverviewResponse(BaseModel):
    total_conversations_today: int
    total_conversations_week: int
    total_conversations_month: int
    sentiment_distribution: dict[str, int]
    category_distribution: dict[str, int]
    total_open_tasks: int
    total_clients: int
    clients_at_risk: int


class WorkloadItem(BaseModel):
    user_id: str
    user_name: str
    open_tasks: int
    in_progress_tasks: int
    completed_tasks_week: int
    assigned_clients: int


class TrendPoint(BaseModel):
    date: str
    conversations: int
    negative_sentiment: int


@router.get("/overview", response_model=OverviewResponse)
async def get_overview(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = today_start.replace(day=1)

    # Conversation counts
    today_count = (await db.execute(
        select(func.count()).where(Conversation.started_at >= today_start)
    )).scalar()

    week_count = (await db.execute(
        select(func.count()).where(Conversation.started_at >= week_start)
    )).scalar()

    month_count = (await db.execute(
        select(func.count()).where(Conversation.started_at >= month_start)
    )).scalar()

    # Sentiment distribution (last 30 days)
    sentiment_rows = (await db.execute(
        select(Conversation.sentiment, func.count())
        .where(
            Conversation.sentiment.isnot(None),
            Conversation.started_at >= now - timedelta(days=30),
        )
        .group_by(Conversation.sentiment)
    )).all()
    sentiment_dist = {row[0].value: row[1] for row in sentiment_rows}

    # Category distribution (last 30 days)
    category_rows = (await db.execute(
        select(Conversation.category, func.count())
        .where(
            Conversation.category.isnot(None),
            Conversation.started_at >= now - timedelta(days=30),
        )
        .group_by(Conversation.category)
    )).all()
    category_dist = {row[0]: row[1] for row in category_rows}

    # Open tasks count
    open_tasks = (await db.execute(
        select(func.count()).where(Task.status != TaskStatus.done)
    )).scalar()

    # Total clients
    total_clients = (await db.execute(select(func.count()).select_from(Client))).scalar()

    # Clients at risk (risk_score > 50)
    at_risk = (await db.execute(
        select(func.count()).where(Client.risk_score > 50)
    )).scalar()

    return OverviewResponse(
        total_conversations_today=today_count,
        total_conversations_week=week_count,
        total_conversations_month=month_count,
        sentiment_distribution=sentiment_dist,
        category_distribution=category_dist,
        total_open_tasks=open_tasks,
        total_clients=total_clients,
        clients_at_risk=at_risk,
    )


@router.get("/workload", response_model=list[WorkloadItem])
async def get_workload(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    week_start = now - timedelta(days=7)

    users_result = await db.execute(select(User).where(User.is_active == True))
    users = users_result.scalars().all()

    items = []
    for user in users:
        open_tasks = (await db.execute(
            select(func.count()).where(
                Task.assigned_user_id == user.id,
                Task.status == TaskStatus.open,
            )
        )).scalar()

        in_progress = (await db.execute(
            select(func.count()).where(
                Task.assigned_user_id == user.id,
                Task.status == TaskStatus.in_progress,
            )
        )).scalar()

        completed_week = (await db.execute(
            select(func.count()).where(
                Task.assigned_user_id == user.id,
                Task.status == TaskStatus.done,
                Task.completed_at >= week_start,
            )
        )).scalar()

        assigned_clients = (await db.execute(
            select(func.count()).where(Client.assigned_user_id == user.id)
        )).scalar()

        items.append(WorkloadItem(
            user_id=str(user.id),
            user_name=user.full_name,
            open_tasks=open_tasks,
            in_progress_tasks=in_progress,
            completed_tasks_week=completed_week,
            assigned_clients=assigned_clients,
        ))

    return items


@router.get("/trends", response_model=list[TrendPoint])
async def get_trends(
    days: int = Query(30, ge=7, le=90),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=days)

    # Daily conversation counts and negative sentiment
    rows = (await db.execute(
        select(
            func.date_trunc("day", Conversation.started_at).label("day"),
            func.count().label("total"),
            func.count(case(
                (Conversation.sentiment.in_([Sentiment.negative, Sentiment.urgent]), 1),
            )).label("negative"),
        )
        .where(Conversation.started_at >= start)
        .group_by("day")
        .order_by("day")
    )).all()

    return [
        TrendPoint(
            date=row[0].strftime("%Y-%m-%d"),
            conversations=row[1],
            negative_sentiment=row[2],
        )
        for row in rows
    ]
