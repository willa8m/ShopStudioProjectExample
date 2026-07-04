from fastapi import APIRouter, Response, status
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from redis import Redis
from sqlalchemy import text

from app.api.deps import DbSession
from app.core.config import get_settings

router = APIRouter()


@router.get("/internal/health/live")
def live() -> dict:
    return {"status": "ok"}


@router.get("/internal/health/ready")
def ready(db: DbSession, response: Response) -> dict:
    checks: dict[str, str] = {}
    settings = get_settings()
    try:
        db.execute(text("select 1"))
        checks["postgres"] = "ok"
    except Exception:
        checks["postgres"] = "fail"
    try:
        Redis.from_url(settings.redis_url).ping()
        checks["redis"] = "ok"
    except Exception:
        checks["redis"] = "fail"
    checks["rabbitmq"] = "configured"
    if any(value == "fail" for value in checks.values()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "ok" if response.status_code != 503 else "degraded", "checks": checks}


@router.get("/internal/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
