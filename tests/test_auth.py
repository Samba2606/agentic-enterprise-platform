from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_register_user():
    response = client.post(
        "/api/auth/register",
        json={
            "username": "pytest_user_2026",
            "email": "pytest_user_2026@example.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code in (201, 409)


def test_login_success():
    response = client.post(
        "/api/auth/login", json={"username": "testuser", "password": "TestPassword123!"}
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_password():
    response = client.post(
        "/api/auth/login",
        json={"username": "testuser", "password": "WrongPassword123!"},
    )

    assert response.status_code == 401


def test_chat_without_token():
    response = client.post(
        "/api/chat", json={"question": "What is the status of ORD-1002?"}
    )

    assert response.status_code in (401, 403)


def test_login_rate_limit():
    responses = []

    for _ in range(7):
        response = client.post(
            "/api/auth/login",
            json={"username": "testuser", "password": "WrongPassword123!"},
        )
        responses.append(response.status_code)

    assert 429 in responses
