from celery import Celery

from app.core.config import get_settings
from app.core.ids import new_id

settings = get_settings()
celery_app = Celery(
    "makedonsky_studio",
    broker=settings.rabbitmq_url,
    backend=settings.redis_url,
)


@celery_app.task(name="orders.send_confirmation")
def send_confirmation(order: dict) -> dict:
    return {"orderId": order["id"], "status": "sent"}


@celery_app.task(name="orders.update_sales_snapshot")
def update_sales_snapshot(order: dict) -> dict:
    return {"orderId": order["id"], "status": "updated"}


@celery_app.task(name="catalog.reindex_search")
def reindex_search() -> dict:
    return {"status": "done"}


def enqueue_order_jobs(order: dict) -> list[str]:
    jobs = []
    for task in (send_confirmation, update_sales_snapshot):
        job_id = new_id("job")
        task.apply_async(args=[order], task_id=job_id)
        jobs.append(job_id)
    return jobs
