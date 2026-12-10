
import pytest

from app import security


def test_password_hash_and_verify():
    password = "ExampleStrongPassword123!"

    hashed = security.hash_password(password)

    assert hashed != password
    assert security.verify_password(password, hashed)
    assert not security.verify_password(
        "WrongPassword123!",
        hashed
    )


def test_access_token_creation_and_verification(monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", "test-secret-key-12345678901234567890")

    user = {
        "id": 1,
        "username": "demo",
        "full_name": "Demo Reviewer",
        "role": "REVIEWER",
        "employee_name": None
    }

    token = security.create_access_token(user)
    payload = security.verify_access_token(token)

    assert payload["username"] == "demo"
    assert payload["role"] == "REVIEWER"


def test_invalid_access_token(monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", "test-secret-key-12345678901234567890")

    with pytest.raises(ValueError):
        security.verify_access_token("invalid.token")


def test_expired_access_token(monkeypatch):
    monkeypatch.setenv("APP_SECRET_KEY", "test-secret-key-12345678901234567890")
    monkeypatch.setattr(security.time, "time", lambda: 1000)

    user = {
        "id": 1,
        "username": "demo",
        "full_name": "Demo Reviewer",
        "role": "REVIEWER",
        "employee_name": None
    }

    token = security.create_access_token(user)

    monkeypatch.setattr(security.time, "time", lambda: 5000)

    with pytest.raises(ValueError):
        security.verify_access_token(token)
