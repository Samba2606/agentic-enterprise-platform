from fastapi.testclient import TestClient

from backend.main import app
from backend.rate_limiter import limiter
import backend.routes.chat as chat_module


client = TestClient(app)


def get_auth_headers():
    limiter.reset()
    response = client.post(
        "/api/auth/login",
        json={
            "username": "testuser",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_chat_success(monkeypatch):
    def fake_ask_agent(question):
        return "Order ORD-1002 is delayed."

    monkeypatch.setattr(
        chat_module,
        "ask_agent",
        fake_ask_agent,
    )

    response = client.post(
        "/api/chat",
        json={"question": "Check order ORD-1002"},
        headers=get_auth_headers(),
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Order ORD-1002 is delayed."


def test_chat_empty_question():
    response = client.post(
        "/api/chat",
        json={"question": ""},
        headers=get_auth_headers(),
    )

    assert response.status_code == 422


def test_chat_rate_limit(monkeypatch):
    limiter.reset()

    monkeypatch.setattr(
        chat_module,
        "ask_agent",
        lambda question: "Test response",
    )

    headers = get_auth_headers()

    responses = []

    for _ in range(22):
        response = client.post(
            "/api/chat",
            json={"question": "Test question"},
            headers=headers,
        )
        responses.append(response.status_code)

    assert 429 in responses

    limiter.reset()
