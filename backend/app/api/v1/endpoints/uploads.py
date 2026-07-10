from fastapi import APIRouter, Depends, File, UploadFile

from app.api.deps import get_settings
from app.core.config import Settings
from app.models.schemas.upload import UploadMetadataResponse
from app.services.upload.handler import save_upload

router = APIRouter()


@router.post("", response_model=UploadMetadataResponse, status_code=201)
async def upload_recording(
    file: UploadFile = File(..., description="Audio or video meeting recording"),
    settings: Settings = Depends(get_settings),
) -> UploadMetadataResponse:
    """Accept an audio or video upload (max 500 MB) and persist it to disk."""
    return await save_upload(file, settings)
