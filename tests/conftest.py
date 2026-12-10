
import pytest

from app import api
from app.security import create_access_token


TEST_SECRET = "test-secret-key-for-compensation-project-123456"


@pytest.fixture
def reviewer_headers(monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", TEST_SECRET)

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
        api,
        "get_user_by_username",
        lambda username: (
            user if username.lower() == "testreviewer" else None
        )
    )

    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def employee_headers(monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", TEST_SECRET)

    user = {
        "id": 9002,
        "username": "testemployee",
        "full_name": "Test Employee",
        "password_hash": "test-hash",
        "role": "EMPLOYEE",
        "employee_name": "Rahul",
        "is_active": True
    }

    monkeypatch.setattr(
        api,
        "get_user_by_username",
        lambda username: (
            user if username.lower() == "testemployee" else None
        )
    )

    token = create_access_token(user)

    return {"Authorization": f"Bearer {token}"}
