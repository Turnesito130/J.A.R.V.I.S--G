# J.A.R.V.I.S backend — first working foundation

This API provides provider-backed conversational chat and persistent per-conversation history in SQLite.

## Run
    python -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    export JARVIS_MODEL_BASE_URL="https://YOUR_OPENAI_COMPATIBLE_PROVIDER/v1"
    export JARVIS_MODEL_API_KEY="..."
    export JARVIS_MODEL_NAME="..."
    export JARVIS_CORS_ORIGINS="https://your-jarvis-host.example"
    uvicorn app:app --host 0.0.0.0 --port 8000

Set secrets in the hosting provider's secret manager, not in Git, HTML, or browser JavaScript. The provider must implement the OpenAI-compatible /chat/completions API. No provider is selected or paid for by this repository.

## Endpoints
- GET /health: service and model configuration status (never returns secrets).
- POST /v1/chat: sends the last 20 messages plus the new user message to the configured model and saves both turns.
- GET /v1/conversations/{id}: returns the last 100 messages for that conversation.

## Honest limits of this first increment
- Persistent memory is conversation history in SQLite, not yet semantic/long-term memory or cross-device identity.
- Chat requires a separately configured model endpoint and API key; without them it returns HTTP 503 rather than pretending to answer.
- No web research, browser automation, email sending, or device control is exposed by this API yet.
- Authentication and user isolation must be added before exposing this API publicly. Keep the service private until then.
- The API does not send email. The existing correo/EmailWorkflow remains a separate approval gate and Gmail OAuth adapter is still required.
