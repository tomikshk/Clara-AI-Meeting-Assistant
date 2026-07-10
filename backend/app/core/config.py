from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    UPLOAD_DIR: Path = BACKEND_ROOT / "uploads"
    MAX_UPLOAD_SIZE_BYTES: int = 500 * 1024 * 1024  # 500 MB

    ALLOWED_EXTENSIONS: frozenset[str] = frozenset(
        {
            # Audio
            ".mp3",
            ".wav",
            ".m4a",
            ".ogg",
            ".flac",
            ".aac",
            # Video
            ".mp4",
            ".webm",
            ".mov",
            ".avi",
            ".mkv",
            ".m4v",
        }
    )

    ALLOWED_MIME_TYPES: frozenset[str] = frozenset(
        {
            "audio/mpeg",
            "audio/wav",
            "audio/x-wav",
            "audio/wave",
            "audio/mp4",
            "audio/m4a",
            "audio/ogg",
            "audio/flac",
            "audio/aac",
            "audio/webm",
            "video/mp4",
            "video/webm",
            "video/quicktime",
            "video/x-msvideo",
            "video/x-matroska",
            "video/m4v",
            "application/octet-stream",
        }
    )


settings = Settings()
