

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture
def client():

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():

        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

    Base.metadata.drop_all(bind=test_engine)


def create_service(client):

    payload = {
        "name": "payment-api",
        "description": "Payment processing service",
        "environment": "production",
        "base_url": "https://payment.example.com",
        "health_check_url": "https://payment.example.com/health",
    }

    response = client.post(
        "/api/v1/services",
        json=payload,
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_create_heartbeat(client):

    service_id = create_service(client)

    response = client.post(
        f"/api/v1/services/{service_id}/heartbeat",
        json={
            "status": "healthy",
            "response_time_ms": 120,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["status"] == "healthy"
    assert data["service_id"] == service_id


def test_service_status_updates_after_heartbeat(client):

    service_id = create_service(client)

    client.post(
        f"/api/v1/services/{service_id}/heartbeat",
        json={
            "status": "degraded",
            "response_time_ms": 500,
        },
    )

    response = client.get(
        f"/api/v1/services/{service_id}"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "degraded"


def test_create_metric(client):

    service_id = create_service(client)

    response = client.post(
        f"/api/v1/services/{service_id}/metrics",
        json={
            "metric_name": "cpu_usage",
            "value": 65.5,
            "unit": "percent",
        },
    )

    assert response.status_code == 201

    assert response.json()["metric_name"] == "cpu_usage"
    assert response.json()["value"] == 65.5


def test_get_metrics(client):

    service_id = create_service(client)

    client.post(
        f"/api/v1/services/{service_id}/metrics",
        json={
            "metric_name": "cpu_usage",
            "value": 65,
            "unit": "percent",
        },
    )

    client.post(
        f"/api/v1/services/{service_id}/metrics",
        json={
            "metric_name": "memory_usage",
            "value": 70,
            "unit": "percent",
        },
    )

    response = client.get(
        f"/api/v1/services/{service_id}/metrics"
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_heartbeat_history(client):

    service_id = create_service(client)

    client.post(
        f"/api/v1/services/{service_id}/heartbeat",
        json={
            "status": "healthy",
            "response_time_ms": 100,
        },
    )

    response = client.get(
        f"/api/v1/services/{service_id}/heartbeats"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_uptime_summary(client):

    service_id = create_service(client)

    for heartbeat_status in [
        "healthy",
        "healthy",
        "healthy",
        "down",
    ]:

        client.post(
            f"/api/v1/services/{service_id}/heartbeat",
            json={
                "status": heartbeat_status,
            },
        )

    response = client.get(
        f"/api/v1/services/{service_id}/uptime"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_heartbeats"] == 4
    assert data["successful_heartbeats"] == 3
    assert data["uptime_percentage"] == 75.0


def test_prometheus_metrics_endpoint(client):

    response = client.get("/metrics")

    assert response.status_code == 200
    assert "text/plain" in response.headers["content-type"]


def test_heartbeat_for_unknown_service(client):

    response = client.post(
        "/api/v1/services/9999/heartbeat",
        json={
            "status": "healthy",
        },
    )

    assert response.status_code == 404

