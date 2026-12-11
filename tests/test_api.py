
from fastapi.testclient import TestClient
from app.api import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_resolve_unknown_employee(reviewer_headers):
    response = client.post(
        "/resolve",
        json={
            "question": "Why did Unknown get commission in December?"
        },
        headers=reviewer_headers
    )

    assert response.status_code == 404


def test_resolve_missing_month(reviewer_headers):
    response = client.post(
        "/resolve",
        json={
            "question": "Why did Kiran get commission?"
        },
        headers=reviewer_headers
    )

    assert response.status_code == 400


def test_resolve_kiran(monkeypatch, reviewer_headers):
    from app import api

    monkeypatch.setattr(
        api,
        "get_commission_record",
        lambda employee, month, year: {
            "id": 1,
            "employee_name": "Kiran",
            "commission_month": "December",
            "commission_year": 2026,
            "sales_amount": 80000,
            "recorded_commission": 0
        }
    )

    monkeypatch.setattr(
        api,
        "load_policy_config",
        lambda: {"test": "policy"}
    )

    monkeypatch.setattr(
        api,
        "run_compensation_workflow",
        lambda record, policy: {
            "case_result": {
                "employee_name": "Kiran",
                "commission_month": "December",
                "commission_year": 2026,
                "sales_amount": 80000,
                "recorded_commission": 0,
                "expected_commission": 0,
                "commission_rate": 0,
                "eligibility": "Not Eligible",
                "validation": "COMMISSION MATCHES",
                "difference": 0,
                "action": "No further action required.",
                "policy_version": "2.0"
            },
            "explanation": "Kiran is not eligible for commission."
        }
    )

    response = client.post(
        "/resolve",
        json={
            "question": "Why did Kiran get 0 commission in December?"
        },
        headers=reviewer_headers
    )

    assert response.status_code == 200
    assert response.json()["employee"] == "Kiran"
    assert response.json()["expected_commission"] == "0"


def test_resolve_short_question(reviewer_headers):
    response = client.post(
        "/resolve",
        json={"question": "Hi"},
        headers=reviewer_headers
    )

    assert response.status_code == 422


def test_resolve_whitespace_question(reviewer_headers):
    response = client.post(
        "/resolve",
        json={"question": "     "},
        headers=reviewer_headers
    )

    assert response.status_code == 422
