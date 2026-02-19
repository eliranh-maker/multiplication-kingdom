import uuid
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.auth import get_current_user
from app.database import get_db
from app.models.client import Client
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskOut(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID
    client_id: uuid.UUID
    client_name: str | None = None
    assigned_user_id: uuid.UUID | None
    title: str
    category: str | None
    priority: str
    status: str
    due_date: date | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class TaskUpdate(BaseModel):
    status: TaskStatus | None = None
    assigned_user_id: uuid.UUID | None = None
    priority: TaskPriority | None = None
    due_date: date | None = None


class TaskCreate(BaseModel):
    conversation_id: uuid.UUID
    client_id: uuid.UUID
    title: str
    category: str | None = None
    priority: TaskPriority = TaskPriority.medium
    assigned_user_id: uuid.UUID | None = None
    due_date: date | None = None


@router.get("", response_model=list[TaskOut])
async def list_tasks(
    status: TaskStatus | None = None,
    assigned_user_id: uuid.UUID | None = None,
    priority: TaskPriority | None = None,
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Task).options(selectinload(Task.client))

    if status:
        query = query.where(Task.status == status)
    if assigned_user_id:
        query = query.where(Task.assigned_user_id == assigned_user_id)
    if priority:
        query = query.where(Task.priority == priority)
    if category:
        query = query.where(Task.category == category)

    query = query.order_by(Task.created_at.desc()).limit(200)
    result = await db.execute(query)
    tasks = result.scalars().all()

    return [
        TaskOut(
            id=t.id,
            conversation_id=t.conversation_id,
            client_id=t.client_id,
            client_name=t.client.display_name or t.client.company_name if t.client else None,
            assigned_user_id=t.assigned_user_id,
            title=t.title,
            category=t.category,
            priority=t.priority.value,
            status=t.status.value,
            due_date=t.due_date,
            created_at=t.created_at,
            completed_at=t.completed_at,
        )
        for t in tasks
    ]


@router.post("", response_model=TaskOut, status_code=201)
async def create_task(
    task_in: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = Task(
        conversation_id=task_in.conversation_id,
        client_id=task_in.client_id,
        assigned_user_id=task_in.assigned_user_id,
        title=task_in.title,
        category=task_in.category,
        priority=task_in.priority,
    )
    if task_in.due_date:
        task.due_date = task_in.due_date
    db.add(task)
    await db.flush()

    # Reload with client
    await db.refresh(task, ["client"])
    return TaskOut(
        id=task.id,
        conversation_id=task.conversation_id,
        client_id=task.client_id,
        client_name=task.client.display_name if task.client else None,
        assigned_user_id=task.assigned_user_id,
        title=task.title,
        category=task.category,
        priority=task.priority.value,
        status=task.status.value,
        due_date=task.due_date,
        created_at=task.created_at,
        completed_at=task.completed_at,
    )


@router.patch("/{task_id}", response_model=TaskOut)
async def update_task(
    task_id: uuid.UUID,
    task_in: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Task).where(Task.id == task_id).options(selectinload(Task.client))
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task_in.status is not None:
        task.status = task_in.status
        if task_in.status == TaskStatus.done:
            from datetime import timezone
            task.completed_at = datetime.now(timezone.utc)
    if task_in.assigned_user_id is not None:
        task.assigned_user_id = task_in.assigned_user_id
    if task_in.priority is not None:
        task.priority = task_in.priority
    if task_in.due_date is not None:
        task.due_date = task_in.due_date

    await db.flush()
    return TaskOut(
        id=task.id,
        conversation_id=task.conversation_id,
        client_id=task.client_id,
        client_name=task.client.display_name if task.client else None,
        assigned_user_id=task.assigned_user_id,
        title=task.title,
        category=task.category,
        priority=task.priority.value,
        status=task.status.value,
        due_date=task.due_date,
        created_at=task.created_at,
        completed_at=task.completed_at,
    )
