import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent))
import app as jarvis
from cognition import classify_task, rank_memories


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"choices": [{"message": {"content": "Respuesta de prueba de JARVIS."}}]}


class FakeAsyncClient:
    last_payload = None
    last_url = None
    last_headers = None

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def post(self, url, json, headers):
        FakeAsyncClient.last_payload = json
        FakeAsyncClient.last_url = url
        FakeAsyncClient.last_headers = headers
        return FakeResponse()


def setup_env(tmp_path, monkeypatch):
    jarvis.DB_PATH = str(tmp_path / "jarvis-test.sqlite3")
    jarvis.API_TOKEN = "test-token"
    jarvis.MODEL_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
    jarvis.MODEL_API_KEY = "gemini-test-key"
    jarvis.MODEL_NAME = "gemini-3.8-flash"
    return TestClient(jarvis.app)


AUTH = {"Authorization": "Bearer test-token"}


def test_health_does_not_expose_provider_secret():
    jarvis.MODEL_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"
    jarvis.MODEL_API_KEY = "super-secret-test-value"
    jarvis.MODEL_NAME = "gemini-3.8-flash"
    result = TestClient(jarvis.app).get("/health")
    assert result.status_code == 200
    assert result.json()["model_configured"] is True
    assert result.json()["model_provider"] == "gemini"
    assert result.json()["model_name"] == "gemini-3.8-flash"
    assert "super-secret-test-value" not in result.text


def test_provider_check_calls_gemini_without_exposing_key(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", FakeAsyncClient)
    response = client.post("/v1/provider/check", headers=AUTH)
    assert response.status_code == 200
    assert response.json() == {
        "ok": True,
        "provider": "gemini",
        "model": "gemini-3.8-flash",
        "response_received": True,
    }
    assert FakeAsyncClient.last_url == "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    assert FakeAsyncClient.last_headers["Authorization"] == "Bearer gemini-test-key"
    assert "gemini-test-key" not in response.text


def test_private_endpoints_require_authentication(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    result = client.get("/v1/memories")
    assert result.status_code == 401


def test_chat_uses_history_and_persists(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", FakeAsyncClient)

    first = client.post(
        "/v1/chat",
        headers=AUTH,
        json={"conversation_id": "persistent-test", "message": "Me llamo Alex"},
    )
    assert first.status_code == 200
    assert first.json()["answer"] == "Respuesta de prueba de JARVIS."
    assert FakeAsyncClient.last_url == "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    assert FakeAsyncClient.last_headers["Authorization"] == "Bearer gemini-test-key"
    assert FakeAsyncClient.last_payload["model"] == "gemini-3.8-flash"

    second = client.post(
        "/v1/chat",
        headers=AUTH,
        json={"conversation_id": "persistent-test", "message": "¿Cómo me llamo?"},
    )
    assert second.status_code == 200
    sent = FakeAsyncClient.last_payload["messages"]
    assert any(m["content"] == "Me llamo Alex" for m in sent)

    history = client.get("/v1/conversations/persistent-test", headers=AUTH)
    assert history.status_code == 200
    assert len(history.json()["messages"]) == 4


def test_karen_memory_import_and_relevant_memory_injection(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", FakeAsyncClient)
    imported = client.post(
        "/v1/memories/import",
        headers=AUTH,
        json={"memories": ["El usuario prefiere respuestas honestas.", "Proyecto JARVIS en español."]},
    )
    assert imported.status_code == 200
    assert imported.json()["added"] == 2

    response = client.post(
        "/v1/chat",
        headers=AUTH,
        json={"conversation_id": "memory-test", "message": "Quiero que seas honesto con JARVIS"},
    )
    assert response.status_code == 200
    messages = FakeAsyncClient.last_payload["messages"]
    system = messages[0]["content"]
    assert "El usuario prefiere respuestas honestas." in system
    assert response.json()["memory_used"] >= 1


def test_cognitive_helpers_rank_and_classify():
    ranked = rank_memories("proyecto JARVIS", [
        {"id": 1, "content": "Mi comida favorita es la pizza."},
        {"id": 2, "content": "Proyecto JARVIS: asistente en español."},
    ])
    assert ranked[0]["id"] == 2
    assert classify_task("Investiga el proyecto y compara opciones")["kind"] in ("búsqueda", "investigación", "planificación")


def test_memory_retrieval_excludes_unrelated_recent_items():
    from cognition import rank_memories
    memories = [
        {"id": 1, "content": "El usuario está desarrollando JARVIS y quiere una IA conversacional."},
        {"id": 2, "content": "Su comida favorita es la pizza."},
        {"id": 3, "content": "El usuario quiere honestidad absoluta en las respuestas."},
    ]
    ranked = rank_memories("cómo mejorar el cerebro conversacional de JARVIS", memories)
    assert ranked
    assert ranked[0]["id"] == 1
    assert 2 not in [item["id"] for item in ranked]


def test_intent_detection_understands_current_information_requests():
    assert classify_task("¿Qué ha pasado hoy en tecnología?")["needs_web"] is True
    assert classify_task("Investiga opciones de modelos Gemini")["needs_web"] is True
    assert classify_task("Explícame qué es una red neuronal")["needs_web"] is False


def test_conversation_prompt_and_longer_history_are_sent_to_gemini(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", FakeAsyncClient)
    for index in range(24):
        response = client.post("/v1/chat", headers=AUTH, json={
            "conversation_id": "long-context",
            "message": f"Mensaje de contexto {index}",
        })
        assert response.status_code == 200
    sent = FakeAsyncClient.last_payload["messages"]
    assert sent[0]["role"] == "system"
    assert "Mantén el hilo entre turnos" in sent[0]["content"]
    assert any("Mensaje de contexto 12" in item["content"] for item in sent if item["role"] == "user")
    assert len([item for item in sent if item["role"] == "user"]) >= 12


def test_initial_project_memories_are_seeded_once(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    first = client.get("/v1/memories", headers=AUTH)
    assert first.status_code == 200
    contents = [item["content"] for item in first.json()["memories"]]
    assert any("honestidad absoluta" in value.lower() for value in contents)
    assert any("integracion/reutilizacion-proyectos" in value for value in contents)
    first_count = first.json()["count"]
    client.delete(f"/v1/memories/{first.json()['memories'][0]['id']}", headers=AUTH)
    second = client.get("/v1/memories", headers=AUTH)
    assert second.json()["count"] == first_count - 1


def test_local_brain_fallback_is_honest_and_persistent(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    jarvis.MODEL_BASE_URL = ""
    jarvis.MODEL_API_KEY = ""
    jarvis.MODEL_NAME = ""
    response = client.post("/v1/chat", headers=AUTH, json={
        "conversation_id": "fallback", "message": "¿Qué puedes hacer?"
    })
    assert response.status_code == 200
    assert response.json()["model"] == "jarvis-local-router-v1"
    assert "falta conectar un modelo" in response.json()["answer"]
    history = client.get("/v1/conversations/fallback", headers=AUTH)
    assert len(history.json()["messages"]) == 2


def test_research_endpoint_returns_sources_without_claiming_exhaustiveness(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setattr(jarvis, "search_web", lambda query, limit: [
        {"title": "Fuente de prueba", "url": "https://example.org", "snippet": "Resumen"}
    ])
    response = client.post("/v1/research", headers=AUTH, json={"query": "tema de prueba"})
    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["results"][0]["url"] == "https://example.org"
    assert "no una verificación exhaustiva" in response.json()["note"]


def test_tool_endpoint_calculates_and_rejects_code_execution(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    result = client.post("/v1/tools/execute", headers=AUTH, json={
        "name": "calculate", "arguments": {"expression": "(12 + 8) * 3"}
    })
    assert result.status_code == 200
    assert result.json()["result"] == 60
    blocked = client.post("/v1/tools/execute", headers=AUTH, json={
        "name": "calculate", "arguments": {"expression": "__import__('os').system('echo unsafe')"}
    })
    assert blocked.status_code == 422


def test_tools_module_has_bounded_text_count():
    from tools import run_tool
    result = run_tool("word_count", {"text": "JARVIS memoria persistente"})
    assert result["words"] == 3
    assert result["characters"] == 26



def test_terminal_api_is_disabled_outside_codespaces(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.delenv("CODESPACES", raising=False)
    monkeypatch.setenv("JARVIS_TERMINAL_ENABLED", "true")
    result = client.get("/v1/code/terminal/capabilities", headers=AUTH)
    assert result.status_code == 200
    assert result.json()["available"] is False


def test_terminal_requires_codespaces_and_explicit_code_execution_approval(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setenv("JARVIS_TERMINAL_ENABLED", "true")
    from agent_workspace import WORKSPACE_ROOT
    workspace_id = "a" * 32
    root = WORKSPACE_ROOT / workspace_id
    root.mkdir(parents=True, exist_ok=True)
    (root / ".git").mkdir(exist_ok=True)
    try:
        denied = client.post(
            f"/v1/code/workspaces/{workspace_id}/terminal",
            headers=AUTH,
            json={"command": "python_compile", "confirm_execution": False},
        )
        assert denied.status_code == 422
        assert "Confirma la ejecución" in denied.json()["detail"]

        unknown = client.post(
            f"/v1/code/workspaces/{workspace_id}/terminal",
            headers=AUTH,
            json={"command": "rm -rf /", "confirm_execution": True},
        )
        assert unknown.status_code == 422
        assert "Comando no permitido" in unknown.json()["detail"]
    finally:
        import shutil
        shutil.rmtree(root, ignore_errors=True)


def test_terminal_command_runs_without_shell_and_returns_bounded_output(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setenv("JARVIS_TERMINAL_ENABLED", "true")
    from agent_workspace import WORKSPACE_ROOT
    workspace_id = "b" * 32
    root = WORKSPACE_ROOT / workspace_id
    root.mkdir(parents=True, exist_ok=True)
    (root / ".git").mkdir(exist_ok=True)
    try:
        result = client.post(
            f"/v1/code/workspaces/{workspace_id}/terminal",
            headers=AUTH,
            json={"command": "pwd"},
        )
        assert result.status_code == 200
        assert result.json()["exit_code"] == 0
        assert workspace_id in result.json()["output"]
    finally:
        import shutil
        shutil.rmtree(root, ignore_errors=True)


def test_project_sync_endpoint_requires_auth_and_syncs_to_workspace(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    from agent_workspace import WORKSPACE_ROOT
    workspace_id = "c" * 32
    root = WORKSPACE_ROOT / workspace_id
    root.mkdir(parents=True, exist_ok=True)
    (root / ".git").mkdir(exist_ok=True)
    try:
        denied = client.put(f"/v1/code/workspaces/{workspace_id}/sync", json={
            "files": [{"path": "src/main.py", "content": "print('hello')"}]
        })
        assert denied.status_code == 401
        result = client.put(f"/v1/code/workspaces/{workspace_id}/sync", headers=AUTH, json={
            "files": [
                {"path": "src/main.py", "content": "print('hello')"},
                {"path": "README.md", "content": "Synced project"},
            ]
        })
        assert result.status_code == 200
        assert result.json()["synced"] == 2
        assert (root / "src/main.py").read_text() == "print('hello')"
        bad = client.put(f"/v1/code/workspaces/{workspace_id}/sync", headers=AUTH, json={
            "files": [{"path": "../outside.txt", "content": "no"}]
        })
        assert bad.status_code == 422
    finally:
        import shutil
        shutil.rmtree(root, ignore_errors=True)


class FakeCodeAgentResponse:
    def raise_for_status(self):
        return None

    def json(self):
        import json
        return {"choices": [{"message": {"content": json.dumps({
            "summary": "Añadir una página de inicio sencilla.",
            "changes": [{"path": "index.html", "content": "<!doctype html><title>Demo</title>"}],
        })}}]}


class FakeCodeAgentClient:
    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def post(self, url, json, headers):
        assert url.endswith("/chat/completions")
        assert headers["Authorization"] == "Bearer gemini-test-key"
        return FakeCodeAgentResponse()


def test_code_agent_prepares_plan_without_writing_until_approval(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    import agent_workspace
    root = tmp_path / "workspaces"
    workspace_id = "d" * 32
    repo = root / workspace_id
    (repo / ".git").mkdir(parents=True)
    (repo / "main.py").write_text("print('before')", encoding="utf-8")
    monkeypatch.setattr(agent_workspace, "WORKSPACE_ROOT", root)
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", FakeCodeAgentClient)
    plan = client.post("/v1/code/agent/plan", headers=AUTH, json={
        "workspace_id": workspace_id, "task": "Añade una página HTML de inicio."
    })
    assert plan.status_code == 200
    assert plan.json()["requires_user_approval"] is True
    assert not (repo / "index.html").exists()
    files = plan.json()["changes"]
    denied = client.post("/v1/code/agent/apply", headers=AUTH, json={
        "workspace_id": workspace_id, "files": files, "approved": False
    })
    assert denied.status_code == 409
    assert not (repo / "index.html").exists()
    applied = client.post("/v1/code/agent/apply", headers=AUTH, json={
        "workspace_id": workspace_id, "files": files, "approved": True
    })
    assert applied.status_code == 200
    assert (repo / "index.html").read_text() == "<!doctype html><title>Demo</title>"


def test_code_agent_plan_rejects_unsafe_generated_paths(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)
    import agent_workspace
    root = tmp_path / "workspaces"
    workspace_id = "e" * 32
    repo = root / workspace_id
    (repo / ".git").mkdir(parents=True)
    monkeypatch.setattr(agent_workspace, "WORKSPACE_ROOT", root)
    class UnsafeResponse(FakeCodeAgentResponse):
        def json(self):
            import json
            return {"choices": [{"message": {"content": json.dumps({
                "summary": "unsafe", "changes": [{"path": "../escape.txt", "content": "x"}]
            })}}]}
    class UnsafeClient(FakeCodeAgentClient):
        async def post(self, url, json, headers):
            return UnsafeResponse()
    monkeypatch.setattr(jarvis.httpx, "AsyncClient", UnsafeClient)
    response = client.post("/v1/code/agent/plan", headers=AUTH, json={
        "workspace_id": workspace_id, "task": "Modifica la aplicación con cuidado."
    })
    assert response.status_code == 422
    assert not (tmp_path / "escape.txt").exists()


def test_complex_chat_runs_a_quality_review_pass(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)

    class CountingClient(FakeAsyncClient):
        calls = 0

        async def post(self, url, json, headers):
            type(self).calls += 1
            return FakeResponse()

    monkeypatch.setattr(jarvis.httpx, "AsyncClient", CountingClient)
    response = client.post("/v1/chat", headers=AUTH, json={
        "conversation_id": "review-pass",
        "message": "Diseña una arquitectura completa para un proyecto y explica sus fases paso a paso.",
    })
    assert response.status_code == 200
    assert CountingClient.calls == 2


def test_short_comparison_request_runs_quality_review(tmp_path, monkeypatch):
    client = setup_env(tmp_path, monkeypatch)

    class CountingClient(FakeAsyncClient):
        calls = 0

        async def post(self, url, json, headers):
            type(self).calls += 1
            return FakeResponse()

    monkeypatch.setattr(jarvis.httpx, "AsyncClient", CountingClient)
    response = client.post("/v1/chat", headers=AUTH, json={
        "conversation_id": "short-comparison",
        "message": "Compara A y B.",
    })
    assert response.status_code == 200
    assert CountingClient.calls == 2
