from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def envelope(data: Any = None, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"data": jsonable_encoder(data), "meta": meta or {}, "error": None}


def error_response(
    *,
    code: str,
    message: str,
    status_code: int,
    details: dict[str, Any] | None = None,
    request_id: str | None = None,
) -> JSONResponse:
    meta = {"requestId": request_id} if request_id else {}
    return JSONResponse(
        status_code=status_code,
        content={
            "data": None,
            "meta": meta,
            "error": {"code": code, "message": message, "details": details or {}},
        },
    )
