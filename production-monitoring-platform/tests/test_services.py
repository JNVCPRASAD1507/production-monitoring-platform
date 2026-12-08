

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.models.service import Service


TEST_DATABASE_URL = "sqlite://"


test_engine = create_engine(
    TEST_DATABASE_URL,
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


def sample_service():
    return {
        "name": "payment-api",
        "description": "Payment processing service",
        "environment": "production",
        "base_url": "https://payment.example.com",
        "health_check_url": "https://payment.example.com/health",
    }


def test_create_service(client):

    response = client.post(
        "/api/v1/services",
        json=sample_service(),
    )

    assert response.status_code == 201
    assert response.json()["name"] == "payment-api"


def test_get_services(client):

    client.post(
        "/api/v1/services",
        json=sample_service(),
    )

    response = client.get("/api/v1/services")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_duplicate_service(client):

    client.post(
        "/api/v1/services",
        json=sample_service(),
    )

    response = client.post(
        "/api/v1/services",
        json=sample_service(),
    )

    assert response.status_code == 409


def test_update_service(client):

    create_response = client.post(
        "/api/v1/services",
        json=sample_service(),
    )

    service_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/services/{service_id}",
        json={"is_active": False},
    )

    assert response.status_code == 200
    assert response.json()["is_active"] is False


def test_delete_service(client):

    create_response = client.post(
        "/api/v1/services",
        json=sample_service(),
    )

    service_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/services/{service_id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/v1/services/{service_id}"
    )

    assert get_response.status_code == 404


def test_service_not_found(client):

    response = client.get("/api/v1/services/9999")

    assert response.status_code == 404


def test_invalid_environment(client):

    data = sample_service()
    data["environment"] = "testing-invalid"

    response = client.post(
        "/api/v1/services",
        json=data,
    )

    assert response.status_code == 422

