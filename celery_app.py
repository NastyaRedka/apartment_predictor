import os
from celery import Celery

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672//")
REDIS_URL    = os.getenv("REDIS_URL",    "redis://localhost:6379/0")

celery_app = Celery(
    "apartment_predictor",
    broker=RABBITMQ_URL,
    backend=REDIS_URL,
    include=["tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Europe/Kyiv",
    task_track_started=True,
    result_expires=3600,
)
