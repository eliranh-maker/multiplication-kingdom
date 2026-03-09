from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "aai",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Jerusalem",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Periodic tasks
celery_app.conf.beat_schedule = {
    "close-stale-conversations": {
        "task": "app.workers.tasks.close_stale_conversations",
        "schedule": 300.0,  # Every 5 minutes
    },
}
