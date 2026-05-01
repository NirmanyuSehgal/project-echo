import os
from celery import Celery
from celery.schedules import crontab

# Get Redis URL from environment or default to local
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Celery requires explicit SSL cert config for rediss:// URLs
if REDIS_URL.startswith("rediss://") and "ssl_cert_reqs" not in REDIS_URL:
    REDIS_URL += "?ssl_cert_reqs=CERT_NONE"

celery_app = Celery(
    "echo_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

celery_app.autodiscover_tasks(["app.tasks", "app.services"], related_name="tasks")
celery_app.autodiscover_tasks(["app.services"], related_name="proactive_service")

# Optional configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

from celery.schedules import crontab

# Configure Celery Beat for periodic tasks
celery_app.conf.beat_schedule = {
    "evaluate-proactive-engagement-hourly": {
        "task": "app.services.proactive_service.evaluate_proactive_engagement",
        "schedule": crontab(minute=0),  # Run every hour at the top of the hour
    },
}
