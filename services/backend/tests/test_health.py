from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.main import app


def test_healthz_returns_backend_metadata() -> None:
    client = TestClient(app)

    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Claw Agent Backend",
        "environment": "development",
        "version": "0.1.0",
    }
