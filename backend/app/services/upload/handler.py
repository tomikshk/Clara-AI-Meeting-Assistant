import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import Settings
from app.models.schemas.upload import UploadMetadataResponse

CHUNK_SIZE = 1024 * 1024  # 1 MB


def _validate_filename(filename: str | None, settings: Settings) -> str:
    if not filename or not filename.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    name = Path(filename).name
    if name.startswith(".") or ".." in name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename.",
        )

    extension = Path(name).suffix.lower()
    if extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={
                "message": "Unsupported file format.",
                "allowed_formats": sorted(ext.lstrip(".") for ext in settings.ALLOWED_EXTENSIONS),
            },
        )

    return name


def _validate_content_type(content_type: str | None, settings: Settings) -> None:
    if content_type and content_type not in settings.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={
                "message": "Unsupported content type.",
                "content_type": content_type,
            },
        )


async def save_upload(file: UploadFile, settings: Settings) -> UploadMetadataResponse:
    original_filename = _validate_filename(file.filename, settings)
    _validate_content_type(file.content_type, settings)

    extension = Path(original_filename).suffix.lower()
    file_id = str(uuid.uuid4())
    stored_filename = f"{file_id}{extension}"
    destination = settings.UPLOAD_DIR / stored_filename

    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    total_bytes = 0
    try:
        with destination.open("wb") as buffer:
            while True:
                chunk = await file.read(CHUNK_SIZE)
                if not chunk:
                    break

                total_bytes += len(chunk)
                if total_bytes > settings.MAX_UPLOAD_SIZE_BYTES:
                    raise HTTPException(
                        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                        detail={
                            "message": "File exceeds maximum allowed size.",
                            "max_size_bytes": settings.MAX_UPLOAD_SIZE_BYTES,
                            "max_size_mb": settings.MAX_UPLOAD_SIZE_BYTES // (1024 * 1024),
                        },
                    )

                buffer.write(chunk)
    except HTTPException:
        destination.unlink(missing_ok=True)
        raise
    except OSError as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded file.",
        ) from exc
    finally:
        await file.close()

    if total_bytes == 0:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    return UploadMetadataResponse(
        id=file_id,
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_size_bytes=total_bytes,
        format=extension.lstrip("."),
        content_type=file.content_type,
        file_path=stored_filename,
        uploaded_at=datetime.now(timezone.utc),
    )
