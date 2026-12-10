
import base64
import hashlib
import hmac
import json
import os
import time

from dotenv import load_dotenv

load_dotenv()

PASSWORD_ITERATIONS = 600000
TOKEN_EXPIRY_MINUTES = 60


def get_secret_key():
    """Load the application signing key from .env."""

    secret = os.getenv("APP_SECRET_KEY")

    if not secret or len(secret) < 32:
        raise RuntimeError(
            "APP_SECRET_KEY is missing or too short. "
            "Configure it in the project's .env file."
        )

    return secret.encode("utf-8")


def encode_base64(data):
    return base64.urlsafe_b64encode(data).decode("utf-8").rstrip("=")


def decode_base64(value):
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def hash_password(password):
    """Hash a password using PBKDF2-HMAC-SHA256."""

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    salt = os.urandom(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS
    )

    return (
        f"pbkdf2_sha256${PASSWORD_ITERATIONS}$"
        f"{encode_base64(salt)}${encode_base64(password_hash)}"
    )


def verify_password(password, stored_hash):
    """Verify a password against its stored hash."""

    try:
        algorithm, iterations, salt, expected_hash = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations)

        if iterations < 1 or iterations > 2000000:
            return False

        salt_bytes = decode_base64(salt)
        expected_bytes = decode_base64(expected_hash)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt_bytes,
            iterations
        )

        return hmac.compare_digest(
            actual_hash,
            expected_bytes
        )

    except (ValueError, TypeError, AttributeError):
        return False


def create_access_token(user):
    """Create a signed, time-limited access token."""

    now = int(time.time())

    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "full_name": user["full_name"],
        "role": user["role"],
        "employee_name": user["employee_name"],
        "iat": now,
        "exp": now + TOKEN_EXPIRY_MINUTES * 60
    }

    payload_bytes = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True
    ).encode("utf-8")

    encoded_payload = encode_base64(payload_bytes)

    signature = hmac.new(
        get_secret_key(),
        encoded_payload.encode("utf-8"),
        hashlib.sha256
    ).digest()

    encoded_signature = encode_base64(signature)

    return f"{encoded_payload}.{encoded_signature}"


def verify_access_token(token):
    """Verify token signature and expiry."""

    try:
        encoded_payload, encoded_signature = token.split(".")

        expected_signature = hmac.new(
            get_secret_key(),
            encoded_payload.encode("utf-8"),
            hashlib.sha256
        ).digest()

        supplied_signature = decode_base64(encoded_signature)

        if not hmac.compare_digest(
            expected_signature,
            supplied_signature
        ):
            raise ValueError("Invalid token signature.")

        payload = json.loads(
            decode_base64(encoded_payload).decode("utf-8")
        )

        if not isinstance(payload, dict):
            raise ValueError("Invalid token payload.")

        required_fields = ("sub", "username", "role", "exp")

        if not all(field in payload for field in required_fields):
            raise ValueError("Incomplete token payload.")

        if not isinstance(payload["exp"], int):
            raise ValueError("Invalid token expiry.")

        if payload["exp"] <= int(time.time()):
            raise ValueError("Access token has expired.")

        if payload["role"] not in ("EMPLOYEE", "REVIEWER"):
            raise ValueError("Invalid user role.")

        return payload

    except RuntimeError:
        raise

    except Exception as error:
        raise ValueError("Invalid or expired access token.") from error
