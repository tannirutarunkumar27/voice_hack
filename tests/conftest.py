import pytest
from fastapi.testclient import TestClient

from app import auth, db
from app.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """A fresh, seeded database and an unauthenticated client per test."""
    monkeypatch.setenv("MAALCHECK_DB", str(tmp_path / "test.db"))
    monkeypatch.delenv("MAALCHECK_PIN", raising=False)
    auth._fails.clear()
    db.init_db(force_seed=True)
    return TestClient(app)
