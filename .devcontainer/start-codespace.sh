#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
GEV_DIR="$ROOT/GOD'S EYE VIEW"
JARVIS_DIR="$GEV_DIR/public/jarvis"

if [[ -z "${CODESPACE_NAME:-}" || -z "${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}" ]]; then
  echo "This launcher is intended for GitHub Codespaces."
  exit 1
fi

mkdir -p "$JARVIS_DIR"
cp "$ROOT/interfaz/index.html" "$JARVIS_DIR/index.html"

FORWARDED_HOST="${CODESPACE_NAME}-4173.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
API_HOST="${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"

if [[ ! -f /tmp/gods-eye-view.pid ]] || ! kill -0 "$(cat /tmp/gods-eye-view.pid)" 2>/dev/null; then
  cd "$GEV_DIR"
  HOST=0.0.0.0 PORT=4173 GEV_ALLOWED_HOSTS="$FORWARDED_HOST" GEV_EMBED_FRAME_ANCESTORS="'self'" nohup npm run dev -- --host 0.0.0.0 --port 4173 --strictPort > /tmp/gods-eye-view.log 2>&1 < /dev/null &
  echo $! > /tmp/gods-eye-view.pid
  echo "Started GOD'S EYE VIEW on port 4173."
else
  echo "GOD'S EYE VIEW is already running."
fi

if [[ ! -f /tmp/jarvis-api.pid ]] || ! kill -0 "$(cat /tmp/jarvis-api.pid)" 2>/dev/null; then
  cd "$ROOT/backend"
  export JARVIS_CORS_ORIGINS="https://$FORWARDED_HOST"
  export JARVIS_TERMINAL_ENABLED="${JARVIS_TERMINAL_ENABLED:-false}"
  nohup python -m uvicorn app:app --host 0.0.0.0 --port 8000 > /tmp/jarvis-api.log 2>&1 < /dev/null &
  echo $! > /tmp/jarvis-api.pid
  echo "Started J.A.R.V.I.S API on private port 8000."
else
  echo "J.A.R.V.I.S API is already running."
fi

echo "Open port 4173 for the J.A.R.V.I.S console."
echo "Set API URL in Ajustes to https://$API_HOST"
echo "Set JARVIS_API_TOKEN as a Codespaces secret before using authenticated features."
echo "Terminal execution stays disabled unless JARVIS_TERMINAL_ENABLED=true is explicitly configured."
