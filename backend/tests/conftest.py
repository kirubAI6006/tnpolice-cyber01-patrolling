import os
import tempfile

os.environ["APP_ENV"] = "demo"
os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="cpdi-test-")
os.environ["SECRET_KEY"] = "test-secret"

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def client():
    from app.main import app
    from app import seed
    with TestClient(app) as c:
        seed.main()
        yield c


def token(client, role: str) -> dict:
    r = client.post("/api/v1/auth/login", json={"email": f"{role}@demo.local", "password": "ChangeMe-Demo-2026"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
