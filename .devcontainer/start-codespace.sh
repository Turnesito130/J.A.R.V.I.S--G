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

if [[ -f /tmp/gods-eye-view.pid ]] && kill -0 "$(cat /tmp/gods-eye-view.pid)" 2>/dev/null; then
  echo "GOD'S EYE VIEW is already running."
  exit 0
fi

FORWARDED_HOST="${CODESPACE_NAME}-4173.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
cd "$GEV_DIR"
HOST=0.0.0.0 PORT=4173 GEV_ALLOWED_HOSTS="$FORWARDED_HOST" GEV_EMBED_FRAME_ANCESTORS="'self'" nohup npm run dev -- --host 0.0.0.0 --port 4173 --strictPort > /tmp/gods-eye-view.log 2>&1 < /dev/null &
echo $! > /tmp/gods-eye-view.pid

echo "Starting GOD'S EYE VIEW."
echo "Open the forwarded port 4173, then visit /jarvis/ for the J.A.R.V.I.S console."
echo "If the server does not start, inspect /tmp/gods-eye-view.log."
