from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    head, *tail = value.split("_")
    return head + "".join(part.capitalize() for part in tail)


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        from_attributes=True,
        populate_by_name=True,
        use_enum_values=True,
    )


class ErrorEnvelope(BaseModel):
    data: None
    meta: dict[str, Any]
    error: dict[str, Any]


def dump_model(model: BaseModel) -> dict[str, Any]:
    return model.model_dump(by_alias=True, mode="json")


def iso_datetime(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")
