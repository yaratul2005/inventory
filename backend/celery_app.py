from celery import Celery

from .config import settings


celery = Celery(
    "inv_app",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)


@celery.task
def ping() -> str:
    """
    Simple test task to verify Celery is working.
    Call from Python shell or another service:

        from backend.celery_app import ping
        ping.delay()
    """

    return "pong"


