
from fastapi.testclient import TestClient
from app.api import app

client = TestClient(app)


def test_dashboard_page_loads():
    response = client.get("/dashboard")

    assert response.status_code == 200

    assert "Clarity in every commission decision." in response.text
    assert 'id="reviewRows"' in response.text
    assert 'id="loginForm"' in response.text
    assert 'id="approveButton"' in response.text
    assert 'id="rejectButton"' in response.text
