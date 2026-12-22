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

required = ("fastapi", "uvicorn", "telegram", "faiss", "sentence_transformers", "jinja2", "dotenv", "httpx", "requests")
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
if ! "$python" - <<'PY_CHECK'
from pathlib import Path

from dotenv import load_dotenv

from legalrag.config import env
from legalrag.retrieval.config import RetrievalConfig

root = Path.cwd()
load_dotenv(root / ".env")
config = RetrievalConfig(root)
backend = env("RETRIEVAL_BACKEND", "dense").lower()
manifests = [config.bm25_path / "manifest.json"]
if backend != "bm25":
    manifests.append(config.faiss_manifest_path)
if not config.article_path.is_file() or any(not path.is_file() for path in manifests):
    raise SystemExit(
        f"Prepared retrieval data is missing. Need {config.article_path} and {manifests}. "
        "Run the data preparation and retrieval build notebooks first."
    )
PY_CHECK
then
  exit 1
fi

export LEGALRAG_API_URL="${LEGALRAG_API_URL:-http://127.0.0.1:$port}"

api_pid=""
bot_pid=""
cleanup() {
  trap - EXIT INT TERM
  if [[ -n "$bot_pid" ]]; then kill "$bot_pid" 2>/dev/null || true; fi
  if [[ -n "$api_pid" ]]; then kill "$api_pid" 2>/dev/null || true; fi
  if [[ -n "$bot_pid" ]]; then wait "$bot_pid" 2>/dev/null || true; fi
  if [[ -n "$api_pid" ]]; then wait "$api_pid" 2>/dev/null || true; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

"$python" -m uvicorn legalrag.web.main:app --host "$host" --port "$port" &
api_pid=$!

# Telegram is optional; the web app can run without a bot token.
bot_enabled="$("$python" - "$project_root" <<'PY'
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

echo "FastAPI: http://127.0.0.1:$port/"
if [[ -n "$bot_pid" ]]; then
  echo "Telegram bot running."
else
  echo "Telegram bot skipped (no token configured)."
fi
echo "Press Ctrl+C to stop all started services."

while kill -0 "$api_pid" 2>/dev/null && { [[ -z "$bot_pid" ]] || kill -0 "$bot_pid" 2>/dev/null; }; do
  sleep 1
done

echo "One process exited; stopping the other." >&2
exit 1
