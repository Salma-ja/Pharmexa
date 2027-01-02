"""Unit tests for the Pharmexa FastAPI starter service."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_returns_running_status() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"project": "Pharmexa", "status": "running"}


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_unknown_route_returns_404() -> None:
    response = client.get("/does-not-exist")
    assert response.status_code == 404
