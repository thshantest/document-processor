"""Integration tests for the main application endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_endpoint(client):
    """Verify the home endpoint returns a successful response."""
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_health_endpoint(client):
    """Verify the health endpoint returns a successful response."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
