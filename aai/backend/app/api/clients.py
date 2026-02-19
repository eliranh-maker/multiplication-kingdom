import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.auth import get_current_user
from app.database import get_db
from app.models.client import Client
from app.models.conversation import Conversation
from app.models.task import Task, TaskStatus
from app.models.user import User

router = APIRouter(prefix="/api/clients", tags=["clients"])


class ClientOut(BaseModel):
    id: uuid.UUID
    phone_number: str
    display_name: str | None
    company_name: str | None
    assigned_user_id: uuid.UUID | None
    risk_score: int
    last_contact_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ClientDetail(ClientOut):
    open_tasks_count: int = 0
    total_conversations: int = 0


class ClientUpdate(BaseModel):
    display_name: str | None = None
    company_name: str | None = None
    assigned_user_id: uuid.UUID | None = None


class PaginatedClients(BaseModel):
    items: list[ClientOut]
    total: int
    page: int
    page_size: int


@router.get("", response_model=PaginatedClients)
async def list_clients(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    search: str | None = None,
    assigned_user_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Client)

    if search:
        pattern = f"%{search}%"
        query = query.where(
            or_(
                Client.display_name.ilike(pattern),
                Client.company_name.ilike(pattern),
                Client.phone_number.ilike(pattern),
            )
        )
    if assigned_user_id:
        query = query.where(Client.assigned_user_id == assigned_user_id)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    query = query.order_by(Client.last_contact_at.desc().nullslast())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    clients = result.scalars().all()

    return PaginatedClients(
        items=[ClientOut.model_validate(c) for c in clients],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{client_id}", response_model=ClientDetail)
async def get_client(
    client_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Client).where(Client.id == client_id))
    client = result.scalar_one_or_none()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    # Count open tasks
    open_tasks = (await db.execute(
        select(func.count()).where(Task.client_id == client_id, Task.status != TaskStatus.done)
    )).scalar()

    # Count conversations
    total_convs = (await db.execute(
        select(func.count()).where(Conversation.client_id == client_id)
    )).scalar()

    return ClientDetail(
        id=client.id,
        phone_number=client.phone_number,
        display_name=client.display_name,
        company_name=client.company_name,
        assigned_user_id=client.assigned_user_id,
        risk_score=client.risk_score,
        last_contact_at=client.last_contact_at,
        created_at=client.created_at,
        open_tasks_count=open_tasks,
        total_conversations=total_convs,
    )


@router.patch("/{client_id}", response_model=ClientOut)
async def update_client(
    client_id: uuid.UUID,
    client_in: ClientUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Client).where(Client.id == client_id))
    client = result.scalar_one_or_none()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    if client_in.display_name is not None:
        client.display_name = client_in.display_name
    if client_in.company_name is not None:
        client.company_name = client_in.company_name
    if client_in.assigned_user_id is not None:
        client.assigned_user_id = client_in.assigned_user_id

    await db.flush()
    return ClientOut.model_validate(client)
