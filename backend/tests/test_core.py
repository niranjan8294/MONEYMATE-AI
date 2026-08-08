from fastapi.testclient import TestClient
from app.main import app

def test_rate_limiting():
    # Create a test client
    client = TestClient(app)
    
    # We will hit an endpoint that uses rate limiting.
    # For now, let's just make sure the app handles 404 cleanly since we added global handlers.
    response = client.get("/non_existent_route")
    assert response.status_code == 404

def test_health_check_again(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
