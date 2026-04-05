"""
Basic tests for the Finance API.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from app.core.database import Base, get_db
from app.models.models import User, FinancialRecord
from app.core.config import UserRole, TransactionType
from app.services.user_service import hash_password
from datetime import datetime


# Use in-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


Base.metadata.create_all(bind=engine)
app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def create_admin_user(db):
    admin = User(
        username="admin_user",
        email="admin@example.com",
        hashed_password=hash_password("adminpass"),
        role=UserRole.ADMIN,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture(scope="module")
def admin_user():
    db = TestingSessionLocal()
    try:
        return create_admin_user(db)
    finally:
        db.close()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()["data"]
    assert payload["status"] == "ok"
    assert payload["database"] == "connected"


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()["data"]
    assert "message" in payload


def test_create_user(admin_user):
    response = client.post(
        "/api/v1/users/",
        headers={"X-User-Id": str(admin_user.id)},
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "role": "viewer",
        },
    )
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert data["role"] == "viewer"


def test_create_record(admin_user):
    user_response = client.post(
        "/api/v1/users/",
        headers={"X-User-Id": str(admin_user.id)},
        json={
            "username": "recorduser",
            "email": "record@example.com",
            "password": "testpass123",
            "role": "analyst",
        },
    )
    user_id = user_response.json()["data"]["id"]

    response = client.post(
        "/api/v1/records/",
        headers={"X-User-Id": str(admin_user.id)},
        json={
            "amount": 500.0,
            "description": "Test income",
            "category": "salary",
            "transaction_type": "income",
            "transaction_date": datetime.utcnow().isoformat(),
        },
    )
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["amount"] == 500.0
    assert data["category"] == "salary"


def test_rbac_restriction(admin_user):
    viewer_response = client.post(
        "/api/v1/users/",
        headers={"X-User-Id": str(admin_user.id)},
        json={
            "username": "viewer_user",
            "email": "viewer@example.com",
            "password": "testpass123",
            "role": "viewer",
        },
    )
    viewer_id = viewer_response.json()["data"]["id"]

    response = client.post(
        "/api/v1/records/",
        headers={"X-User-Id": str(viewer_id)},
        json={
            "amount": 100.0,
            "description": "Unauthorized expense",
            "category": "misc",
            "transaction_type": "expense",
            "transaction_date": datetime.utcnow().isoformat(),
        },
    )
    assert response.status_code == 403


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
