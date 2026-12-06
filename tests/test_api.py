"""Tests for the public FastAPI contract."""

from fastapi.testclient import TestClient

from api.main import app


client = TestClient(app)


def test_ask_rejects_missing_question() -> None:
    response = client.post("/ask_batched", json={})
    assert response.status_code == 422


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "provider": "fake"}
