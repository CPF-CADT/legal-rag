#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$project_root"

python="${PYTHON:-${VIRTUAL_ENV:+$VIRTUAL_ENV/bin/python}}"
python="${python:-$project_root/.venv/bin/python}"
if [[ ! -x "$python" ]]; then
  echo "Python environment not found. Create .venv and install requirements.txt first." >&2
  exit 1
fi

if ! "$python" - <<'PY'
import importlib.util
import sys

required = ("fastapi", "uvicorn", "telegram", "chromadb", "sentence_transformers", "jinja2", "dotenv", "httpx", "requests")
missing = [name for name in required if importlib.util.find_spec(name) is None]
if missing:
    print(f"Missing Python packages in {sys.executable}: {', '.join(missing)}", file=sys.stderr)
    print(f"Install them with: {sys.executable} -m pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)
PY
then
  exit 1
fi

host="${FASTAPI_HOST:-127.0.0.1}"
port="${FASTAPI_PORT:-8000}"
chroma_host="${CHROMA_HOST:-127.0.0.1}"
chroma_port="${CHROMA_PORT:-8001}"
chroma_path="$project_root/data/dense_retrieval/chroma_db"
chroma_cmd="$(dirname -- "$python")/chroma"

if [[ ! -d "$chroma_path" || ! -s "$project_root/data/dense_retrieval/articles.jsonl" ]]; then
  echo "Prepared retrieval data is missing. Need $chroma_path and data/dense_retrieval/articles.jsonl." >&2
  echo "Build the index with the separate data-pipeline before starting the app." >&2
  exit 1
fi

if [[ ! -x "$chroma_cmd" ]]; then
  echo "Chroma CLI not found at $chroma_cmd. Install requirements.txt in this Python environment." >&2
  exit 1
fi

mkdir -p "$chroma_path"
export CHROMA_HOST="$chroma_host"
export CHROMA_PORT="$chroma_port"
export CHROMA_SSL="false"
export LEGALRAG_API_URL="${LEGALRAG_API_URL:-http://127.0.0.1:$port}"

chroma_pid=""
api_pid=""
bot_pid=""
cleanup() {
  trap - EXIT INT TERM
  if [[ -n "$bot_pid" ]]; then kill "$bot_pid" 2>/dev/null || true; fi
  if [[ -n "$api_pid" ]]; then kill "$api_pid" 2>/dev/null || true; fi
  if [[ -n "$chroma_pid" ]]; then kill "$chroma_pid" 2>/dev/null || true; fi
  if [[ -n "$bot_pid" ]]; then wait "$bot_pid" 2>/dev/null || true; fi
  if [[ -n "$api_pid" ]]; then wait "$api_pid" 2>/dev/null || true; fi
  if [[ -n "$chroma_pid" ]]; then wait "$chroma_pid" 2>/dev/null || true; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

"$chroma_cmd" run --path "$chroma_path" --host "$chroma_host" --port "$chroma_port" &
chroma_pid=$!

echo "Starting Chroma at http://$chroma_host:$chroma_port ..."
ready=0
for _ in $(seq 1 60); do
  if ! kill -0 "$chroma_pid" 2>/dev/null; then
    echo "Chroma exited before becoming ready." >&2
    exit 1
  fi
  if "$python" - "$chroma_host" "$chroma_port" <<'PY'
import sys
import urllib.request

url = f"http://{sys.argv[1]}:{sys.argv[2]}/api/v2/heartbeat"
try:
    urllib.request.urlopen(url, timeout=1).close()
except Exception:
    raise SystemExit(1)
PY
  then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" -ne 1 ]]; then
  echo "Chroma did not become ready within 60 seconds." >&2
  exit 1
fi

"$python" -m uvicorn legalrag.web.main:app --host "$host" --port "$port" &
api_pid=$!

# Telegram is optional; the web app can run without a bot token.
bot_enabled="$($python - "$project_root" <<'PY'
import sys
from pathlib import Path
from dotenv import dotenv_values

root = Path(sys.argv[1])
values = dotenv_values(root / ".env")
values.update(dotenv_values(root / "legalrag" / "telegram" / ".env"))
print("yes" if values.get("TELEGRAM_BOT_TOKEN") else "no")
PY
)"
if [[ "$bot_enabled" == "yes" ]]; then
  "$python" -m legalrag.telegram.main &
  bot_pid=$!
fi

echo "Chroma: http://$chroma_host:$chroma_port | FastAPI: http://127.0.0.1:$port/"
if [[ -n "$bot_pid" ]]; then
  echo "Telegram bot running."
else
  echo "Telegram bot skipped (no token configured)."
fi
echo "Press Ctrl+C to stop all started services."

while kill -0 "$chroma_pid" 2>/dev/null && kill -0 "$api_pid" 2>/dev/null && { [[ -z "$bot_pid" ]] || kill -0 "$bot_pid" 2>/dev/null; }; do
  sleep 1
done

echo "One process exited; stopping the other." >&2
exit 1
