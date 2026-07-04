from datetime import datetime

from pydantic import Field

from app.schemas.common import ApiModel


class CacheInvalidateRequest(ApiModel):
    scope: str = Field(min_length=2, max_length=80)
    keys: list[str] = Field(default_factory=list)


class JobRead(ApiModel):
    id: str
    name: str
    queue: str
    status: str
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
