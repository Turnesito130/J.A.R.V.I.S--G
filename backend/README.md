# J.A.R.V.I.S backend

FastAPI service for provider-backed conversation, SQLite history, and long-term memory adapted from Karen's memory/cognition modules.

## Configure and run

Run from the `backend/` directory:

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

Set secrets in the hosting provider's secret manager. Never commit real tokens or provider keys. The model endpoint must implement OpenAI-compatible `/chat/completions`. No provider is selected or paid for by this repository.

## Endpoints

- `GET /health`: service/model/auth configuration status; no secrets.
- `POST /v1/chat`: authenticated conversation; stores turns and injects up to 8 relevant long-term memories plus recent history.
- `GET /v1/conversations/{id}`: authenticated recent conversation history.
- `GET /v1/memories`: authenticated list of up to 500 memories.
- `POST /v1/memories`: save one explicit memory.
- `POST /v1/memories/import`: import memories from Karen/E.D. backup JSON payload.
- `DELETE /v1/memories/{id}`: delete a memory.

All endpoints except `/health` require `Authorization: Bearer <JARVIS_API_TOKEN>`. The token is entered in J.A.R.V.I.S settings and kept in that browser's local storage; use only a private device and a private HTTPS deployment. Configure exact CORS origins. Do not expose the service without a strong token and a protected host.

## Memory and cognition

`cognition.py` adapts Karen's task classification and lexical memory ranking into a server-side module. Memories are stored in SQLite and selected by relevance for each message, with recent memories as fallback. Karen's old browser memory export (`app: E.D.-2`, `format: 1`) can be imported from the holographic interface. Import the JSON backup from Karen; this repository cannot read private browser storage on its own.

## Honest limits

- This is persistent text memory, not a trained neural network or fine-tuned model.
- Memory is attached to this backend database; cross-device access requires deploying the same secured backend and configuring each device with the same URL/token.
- The model still needs a separately configured provider endpoint and key. Without it, chat returns HTTP 503.
- Deep web research, browser automation, email sending, and device control are not connected to this API yet.
- Email workflow remains a separate approval gate; Gmail OAuth and a real send adapter are still required.
