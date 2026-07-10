import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir()

    test_settings = Settings(UPLOAD_DIR=upload_dir)

    from app.api import deps

    app.dependency_overrides[deps.get_settings] = lambda: test_settings
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_upload_valid_mp3(client: TestClient) -> None:
    content = b"fake audio content"
    response = client.post(
        "/api/v1/uploads",
        files={"file": ("meeting.mp3", io.BytesIO(content), "audio/mpeg")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["original_filename"] == "meeting.mp3"
    assert data["format"] == "mp3"
    assert data["file_size_bytes"] == len(content)
    assert data["content_type"] == "audio/mpeg"
    assert Path(data["stored_filename"]).suffix == ".mp3"


def test_upload_rejects_unsupported_format(client: TestClient) -> None:
    response = client.post(
        "/api/v1/uploads",
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
    )

    assert response.status_code == 415
    assert "Unsupported file format" in response.json()["detail"]["message"]


def test_upload_rejects_empty_file(client: TestClient) -> None:
    response = client.post(
        "/api/v1/uploads",
        files={"file": ("empty.mp3", io.BytesIO(b""), "audio/mpeg")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty."


def test_upload_rejects_oversized_file(tmp_path: Path) -> None:
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir(exist_ok=True)
    small_limit_settings = Settings(UPLOAD_DIR=upload_dir, MAX_UPLOAD_SIZE_BYTES=10)

    from app.api import deps

    app.dependency_overrides[deps.get_settings] = lambda: small_limit_settings
    test_client = TestClient(app)

    response = test_client.post(
        "/api/v1/uploads",
        files={"file": ("big.mp3", io.BytesIO(b"x" * 20), "audio/mpeg")},
    )

    app.dependency_overrides.clear()

    assert response.status_code == 413
    assert "exceeds maximum allowed size" in response.json()["detail"]["message"]
