import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Every test gets its own empty SQLite file, never the real data/ directory.
    monkeypatch.setenv("DATABASE_URL", "sqlite:///%s" % (tmp_path / "test.db"))
    from app.main import app

    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
