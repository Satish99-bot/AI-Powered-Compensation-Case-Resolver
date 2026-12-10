
from fastapi.testclient import TestClient

from app.api import app
from app import api


client = TestClient(app)


def test_login_success(monkeypatch):
    monkeypatch.setenv(
        "APP_SECRET_KEY",
        "test-secret-key-for-compensation-project-123456"
    )

    user = {
        "id": 9001,
        "username": "testreviewer",
        "full_name": "Test Reviewer",
        "password_hash": "test-hash",
        "role": "REVIEWER",
        "employee_name": None,
        "is_active": True
    }

    monkeypatch.setattr(
        api, "get_user_by_username", lambda username: user
    )
    monkeypatch.setattr(
        api, "verify_password", lambda password, stored_hash: True
    )

    response = client.post(
        "/auth/login",
        json={
            "username": "testreviewer",
            "password": "ExamplePassword123!"
        }
    )

    assert response.status_code == 200
    assert response.json()["role"] == "REVIEWER"
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_invalid_user(monkeypatch):
    monkeypatch.setattr(
        api, "get_user_by_username", lambda username: None
    )

    response = client.post(
        "/auth/login",
        json={
            "username": "unknown",
            "password": "ExamplePassword123!"
        }
    )

    assert response.status_code == 401


def test_employee_cannot_view_all_reviews(employee_headers):
    response = client.get(
        "/reviews",
        headers=employee_headers
    )

    assert response.status_code == 403


def test_employee_can_view_own_reviews(
    employee_headers,
    monkeypatch
):
    monkeypatch.setattr(
        api,
        "get_employee_review_cases",
        lambda employee_name: []
    )

    response = client.get(
        "/my-reviews",
        headers=employee_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_reviewer_can_view_all_reviews(
    reviewer_headers,
    monkeypatch
):
    monkeypatch.setattr(
        api,
        "get_review_cases",
        lambda status=None: []
    )

    response = client.get(
        "/reviews",
        headers=reviewer_headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_reviews_require_login():
    response = client.get("/reviews")

    assert response.status_code == 401
