import os
import shutil
import tempfile

# Isolated database and deterministic provider BEFORE the app is imported.
_TMP = tempfile.mkdtemp(prefix="rm_test_")
os.environ["RM_DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["RM_AI_PROVIDER"] = "mock"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.main import app  # noqa: E402
from app.providers.registry import reset_providers  # noqa: E402

HAS_TESSERACT = shutil.which("tesseract") is not None


@pytest.fixture(scope="session")
def client():
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture(autouse=True)
def clean_state(client):
    client.delete("/api/history?scope=all")
    reset_providers()
    yield
    reset_providers()


@pytest.fixture
def settings():
    return get_settings()


@pytest.fixture
def db_session(client):
    from app.db import session as dbs
    with dbs._SessionLocal() as db:
        yield db


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(_TMP, ignore_errors=True)
