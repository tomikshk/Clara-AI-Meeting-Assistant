from datetime import datetime

from pydantic import BaseModel, Field


class UploadMetadataResponse(BaseModel):
    id: str = Field(description="Unique identifier for the uploaded file")
    original_filename: str
    stored_filename: str
    file_size_bytes: int
    format: str = Field(description="File extension without the leading dot")
    content_type: str | None
    file_path: str = Field(description="Relative path within the uploads directory")
    uploaded_at: datetime
