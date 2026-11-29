import importlib
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent))
import app as jarvis


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"choices": [{"message": {"content": "Respuesta de prueba de JARVIS."}}]}


class FakeAsyncClient:
    last_payload = None

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def post(self, url, json, headers):
        FakeAsyncClient.last_payload = json
        return FakeResponse()


def test_health_does_not_expose_provider_secret():
    jarvis.MODEL_BASE_URL = "https://provider.invalid/v1"
    jarvis.MODEL_API_KEY = "super-secret-test-value"
    jarvis.MODEL_NAME = "test-model"
    result = TestClient(jarvis.app).get("/health")
    assert result.status_code == 200
    assert result.json()["model_configured"] is True
    assert "super-secret-test-value" not in result.text


def test_chat_requires_provider_configuration():
    jarvis.MODEL_BASE_URL = ""
    jarvis.MODEL_API_KEY = ""
    jarvis.MODEL_NAME = ""
    result = TestClient(jarvis.app).post(
        "/v1/chat",
        json={"conversation_id": "test", "message": "Hola"},
    )
    assert result.status_code == 503


def test_chat_uses_history_and_persists(tmp_path, monkeypatch):
    jarvis.DB_PATH = str(tmp_path / "jarvis-test.sqlite3")
    jarvis.MODEL_BASE_URL = "https://provider.invalid/v1"
    jarvis.MODEL_API_KEY = "test-key"
    jarvis.MODEL_NAME = "test-model"
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", FakeAsyncClient)
    client = TestClient(jarvis.app)

    first = client.post(
        "/v1/chat",
        json={"conversation_id": "persistent-test", "message": "Me llamo Alex"},
    )
    assert first.status_code == 200
    assert first.json()["answer"] == "Respuesta de prueba de JARVIS."

    second = client.post(
        "/v1/chat",
        json={"conversation_id": "persistent-test", "message": "¿Cómo me llamo?"},
    )
    assert second.status_code == 200
    sent = FakeAsyncClient.last_payload["messages"]
    assert any(m["content"] == "Me llamo Alex" for m in sent)

    history = client.get("/v1/conversations/persistent-test")
    assert history.status_code == 200
    assert len(history.json()["messages"]) == 4
