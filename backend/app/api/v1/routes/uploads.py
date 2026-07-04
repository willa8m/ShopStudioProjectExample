from fastapi import APIRouter, File, UploadFile, status

from app.api.deps import AdminUser
from app.core.responses import envelope
from app.services.uploads import save_upload

router = APIRouter()


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload_file(_: AdminUser, file: UploadFile = File(...)) -> dict:
    return envelope(await save_upload(file))
