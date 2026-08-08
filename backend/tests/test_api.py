from fastapi.testclient import TestClient

def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "version" in data
    assert "database" in data
    assert "redis" in data

def test_create_user(client: TestClient):
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": "test@example.com", "password": "securepassword", "full_name": "Test User"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

def test_login_user(client: TestClient):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test@example.com", "password": "securepassword"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_google_login_not_configured(client: TestClient):
    response = client.get("/api/v1/auth/google/login")
    assert response.status_code == 400
    assert "Google OAuth not configured" in response.json()["detail"]

def test_apple_login_not_configured(client: TestClient):
    response = client.get("/api/v1/auth/apple/login")
    assert response.status_code == 400
    assert "Apple OAuth not configured" in response.json()["detail"]
