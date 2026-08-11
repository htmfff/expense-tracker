import os
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

_TMP_DB = os.path.join(tempfile.mkdtemp(), "test_expenses.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DB}"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def token(client):
    resp = client.post("/api/auth/register", json={"email": "user@test.com", "password": "password123"})
    assert resp.status_code == 201
    return resp.json()["access_token"]


@pytest.fixture()
def auth(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def cleanup():
    from sqlalchemy import delete
    from app.models import Category, Transaction, User

    yield
    with engine.begin() as conn:
        conn.execute(delete(Transaction))
        conn.execute(delete(Category))
        conn.execute(delete(User))