from fastapi import APIRouter, status

from app.api.deps import AdminUser
from app.core.ids import new_id
from app.core.responses import envelope
from app.schemas.admin import CacheInvalidateRequest
from app.workers.tasks import reindex_search

router = APIRouter()


@router.post("/reindex", status_code=status.HTTP_202_ACCEPTED)
def reindex(_: AdminUser) -> dict:
    job_id = new_id("job")
    reindex_search.apply_async(task_id=job_id)
    return envelope({"jobId": job_id, "status": "queued"})


@router.post("/cache/invalidate", status_code=status.HTTP_202_ACCEPTED)
def invalidate_cache(_: AdminUser, payload: CacheInvalidateRequest) -> dict:
    return envelope({"scope": payload.scope, "keys": payload.keys, "status": "accepted"})


@router.get("/jobs/{job_id}")
def get_job(job_id: str, _: AdminUser) -> dict:
    result = reindex_search.AsyncResult(job_id)
    return envelope(
        {
            "id": job_id,
            "name": "catalog.reindex_search",
            "queue": "catalog",
            "status": result.status.lower(),
            "createdAt": None,
            "startedAt": None,
            "finishedAt": None,
        }
    )
