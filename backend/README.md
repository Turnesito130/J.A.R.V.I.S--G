# J.A.R.V.I.S backend

FastAPI service for provider-backed conversation, SQLite history, persistent memory, bounded web research and allowlisted utility tools.

## Configure and run

Run from `backend/`:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export JARVIS_MODEL_BASE_URL="https://YOUR_OPENAI_COMPATIBLE_PROVIDER/v1"
export JARVIS_MODEL_API_KEY="provider-secret"
export JARVIS_MODEL_NAME="your-model-name"
export JARVIS_API_TOKEN="a-long-random-private-token"
export JARVIS_DB_PATH="jarvis.sqlite3"
export JARVIS_CORS_ORIGINS="https://your-jarvis-host.example"
uvicorn app:app --host 0.0.0.0 --port 8000
```

Store secrets in the host's secret manager. Never commit real tokens. The model endpoint must implement OpenAI-compatible `/chat/completions`. No provider is selected or paid for by this repository.

## Endpoints

- `GET /health`: configuration status; no secrets.
- `POST /v1/chat`: authenticated conversation, history and relevant memories. If no model is configured, a limited honest local router handles greetings/help and task classification; it does not pretend to be a generative model.
- `GET /v1/conversations/{id}`: authenticated recent history.
- `GET /v1/memories`, `POST /v1/memories`, `POST /v1/memories/import`, `DELETE /v1/memories/{id}`: persistent memory.
- `POST /v1/research`: web search via DDGS metasearch, 1–8 results. Search results are leads, not exhaustive fact verification.
- `POST /v1/tools/execute`: allowlisted `calculate`, `word_count`, `utc_time` tools.

All routes except `/health` require `Authorization: Bearer <JARVIS_API_TOKEN>`. Configure exact CORS origins. Do not expose the service without a strong token and a protected HTTPS host.

## Memory and cognition

`cognition.py` adapts Karen's task classification and lexical memory ranking. Up to 8 relevant memories are injected per turn. SQLite stores up to 500 memories. Karen's old browser memory export (`app: E.D.-2`, `format: 1`) can be imported from J.A.R.V.I.S settings. The project seeds agreed J.A.R.V.I.S operating principles once per database.

## Safe tools

The utility endpoint never evaluates Python or shell commands. Calculator input is parsed as a restricted arithmetic AST with bounds; unsupported functions, imports, file access and shell execution are rejected.

## Email

The separate `correo/` module implements draft review, full read-aloud, exact-recipient verification, version-bound approval and retry idempotency. Its tests run in CI. Gmail OAuth and a real Gmail send adapter are NOT connected; the interface deliberately keeps Send disabled.

## Honest limits

- The local fallback is a router, not an LLM. A separately hosted model is still required for open-ended generative conversation.
- Research depends on the backend's outbound internet access and the DDGS provider availability; results must be checked.
- The email workflow is a tested approval gate, not a connected mail account.
- Browser automation, arbitrary code execution, device control and autonomous programming are not enabled.
- Cross-device memory requires the same secured backend URL/token on each device.
