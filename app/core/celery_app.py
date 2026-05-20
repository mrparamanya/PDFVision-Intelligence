from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "intellipdf",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.workers.tasks"],
)

celery_app.conf.task_acks_late = True
celery_app.conf.worker_prefetch_multiplier = 1
