from app.schemas.common import ApiModel


class UploadRead(ApiModel):
    url: str
    filename: str
    mime_type: str
    size: int
