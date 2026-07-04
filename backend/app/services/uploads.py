from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import get_settings
from app.core.errors import AppError

MAX_UPLOAD_SIZE = 5 * 1024 * 1024


async def save_upload(file: UploadFile) -> dict:
    settings = get_settings()
    if not file.content_type or not file.content_type.startswith("image/"):
        raise AppError("VALIDATION_ERROR", "Only images are allowed", 422, {"field": "file"})

    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE:
        raise AppError("VALIDATION_ERROR", "File is too large", 422, {"field": "file"})

    suffix = Path(file.filename or "upload").suffix.lower() or ".jpg"
    safe_name = f"{uuid4().hex}{suffix}"
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    target = upload_dir / safe_name
    target.write_bytes(content)

    return {
        "url": f"/uploads/{safe_name}",
        "filename": safe_name,
        "mimeType": file.content_type,
        "size": len(content),
    }
