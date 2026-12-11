
from datetime import datetime, timezone
from decimal import Decimal

from fastapi.testclient import TestClient

from app.api import app
from app import api


client = TestClient(app)


SAMPLE_REVIEW = {
    "id": 1,
    "commission_record_id": 2,
    "employee_name": "Rahul",
    "commission_month": "December",
    "commission_year": 2026,
    "policy_version": "2.0",
    "expected_commission": Decimal("12000.00"),
    "recorded_commission": Decimal("10000.00"),
    "difference": Decimal("2000.00"),
    "status": "PENDING",
    "reviewer_name": None,
    "reviewer_comment": None,
    "created_at": datetime.now(timezone.utc),
    "reviewed_at": None
}


def test_list_review_cases(monkeypatch, reviewer_headers):
    monkeypatch.setattr(
        api,
        "get_review_cases",
        lambda status=None: [SAMPLE_REVIEW]
    )

    response = client.get(
        "/reviews?status=PENDING",
        headers=reviewer_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "PENDING"
    assert response.json()[0]["difference"] == "2000.00"


def test_approve_review_case(monkeypatch, reviewer_headers):
    monkeypatch.setattr(
        api,
        "update_review_case",
        lambda review_id, decision, reviewer_name, reviewer_comment:
            review_id
    )

    response = client.post(
        "/reviews/1/decision",
        json={
            "decision": "APPROVED",
            "reviewer_name": "Test Reviewer",
            "reviewer_comment": "Verified commission discrepancy."
        },
        headers=reviewer_headers
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "APPROVED"
    assert response.json()["review_case_id"] == 1


def test_reject_review_case(monkeypatch, reviewer_headers):
    monkeypatch.setattr(
        api,
        "update_review_case",
        lambda review_id, decision, reviewer_name, reviewer_comment:
            review_id
    )

    response = client.post(
        "/reviews/1/decision",
        json={
            "decision": "REJECTED",
            "reviewer_name": "Test Reviewer",
            "reviewer_comment": "Correction not accepted."
        },
        headers=reviewer_headers
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "REJECTED"


def test_review_case_not_found(monkeypatch, reviewer_headers):
    monkeypatch.setattr(
        api,
        "update_review_case",
        lambda **kwargs: None
    )

    response = client.post(
        "/reviews/999/decision",
        json={
            "decision": "APPROVED",
            "reviewer_name": "Test Reviewer"
        },
        headers=reviewer_headers
    )

    assert response.status_code == 404


def test_invalid_review_decision(reviewer_headers):
    response = client.post(
        "/reviews/1/decision",
        json={
            "decision": "WAITING",
            "reviewer_name": "Test Reviewer"
        },
        headers=reviewer_headers
    )

    assert response.status_code == 422


def test_empty_reviewer_name(reviewer_headers):
    response = client.post(
        "/reviews/1/decision",
        json={
            "decision": "APPROVED",
            "reviewer_name": "   "
        },
        headers=reviewer_headers
    )

    assert response.status_code == 422


def test_discrepancy_creates_review_case(
    monkeypatch,
    reviewer_headers
):
    from app import main

    record = {
        "id": 2,
        "employee_name": "Rahul",
        "commission_month": "December",
        "commission_year": 2026,
        "sales_amount": Decimal("120000"),
        "recorded_commission": Decimal("10000")
    }

    case_result = {
        "employee_name": "Rahul",
        "commission_month": "December",
        "commission_year": 2026,
        "sales_amount": Decimal("120000"),
        "recorded_commission": Decimal("10000"),
        "expected_commission": Decimal("12000"),
        "commission_rate": Decimal("0.10"),
        "eligibility": "Eligible",
        "validation": "DISCREPANCY FOUND",
        "difference": Decimal("2000"),
        "action": "Human compensation analyst review required.",
        "policy_version": "2.0"
    }

    monkeypatch.setattr(
        main, "identify_employee", lambda question: "Rahul"
    )
    monkeypatch.setattr(
        main, "identify_month", lambda question: "December"
    )
    monkeypatch.setattr(
        main, "identify_year", lambda question: 2026
    )
    monkeypatch.setattr(
        api, "get_commission_record", lambda *args: record
    )
    monkeypatch.setattr(
        api, "load_policy_config", lambda: {"test": "policy"}
    )
    monkeypatch.setattr(
        api,
        "run_compensation_workflow",
        lambda record, policy: {
            "case_result": case_result,
            "explanation": "Human review is required."
        }
    )

    created = {}

    def fake_create_review_case(**kwargs):
        created.update(kwargs)
        return 15

    monkeypatch.setattr(
        api, "create_review_case", fake_create_review_case
    )

    response = client.post(
        "/resolve",
        json={
            "question": "Why did Rahul get commission in December?"
        },
        headers=reviewer_headers
    )

    assert response.status_code == 200
    assert response.json()["review_case_id"] == 15
    assert created["commission_record_id"] == 2
    assert created["difference"] == Decimal("2000")
