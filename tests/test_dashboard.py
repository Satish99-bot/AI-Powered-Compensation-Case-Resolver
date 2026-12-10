from fastapi.testclient import TestClient
from app.api import app

client = TestClient(app)


def test_dashboard_page_loads():
    response = client.get("/dashboard")

    assert response.status_code == 200
    assert "Commission review dashboard" in response.text
    assert 'id="reviewRows"' in response.text
    assert 'id="decisionForm"' in response.text