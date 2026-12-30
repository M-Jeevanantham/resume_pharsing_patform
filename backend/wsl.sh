#!/usr/bin/env bash
# Run via wsl.exe -d Ubuntu-26.04 --exec bash backend/wsl.sh check
set -euo pipefail
umask 077
cd -- "$(dirname -- "$0")"
base="$HOME/.local/share/ri-screening"
env="$base/py314"
export PYTHONDONTWRITEBYTECODE=1
case "${1:-check}" in
  logs)
    echo "Following the latest 100 events. Press Ctrl+C to close."
    exec tail -n 100 -F -- "$base/storage/logs/app.log"
    ;;
  setup)
    python3 -c 'import sys; assert sys.version_info[:2] == (3,14), "Python 3.14 required"'
    if [[ ! -x "$env/bin/python" ]]; then python3 -m venv "$env"; fi
    "$env/bin/python" -m pip install --only-binary=:all: -r requirements.lock
    ;;
  check|test|serve) ;;
  *) echo "Expected setup, check, test, logs or serve" >&2; exit 2 ;;
esac
python="$env/bin/python"
if [[ ! -x "$python" ]]; then echo "Run the setup command first." >&2; exit 1; fi
"$python" -m pip check
if [[ "${1:-check}" == serve ]]; then
  export RI_STORAGE_ROOT="$base/storage"
  export APP_ORIGIN=http://localhost:5176
  # Keep the verified matcher warm in the single application worker.
  exec "$python" -c 'from check_spacy import verify; verify(); import uvicorn; uvicorn.run("app.main:app", host="127.0.0.1", port=8016, workers=1, access_log=False)'
fi
# Set the storage override before any test imports application modules.
"$python" - "${1:-check}" <<'PY'
import os
import subprocess
import sys
from tempfile import TemporaryDirectory

scripts = ["check_spacy"]
if sys.argv[1] == "test":
    scripts.extend(["check_logging", "check_auth", "check_db", "check_upload", "check_validation",
                    "check_extraction", "check_fullstack", "check_recovery"])
for script in scripts:
    with TemporaryDirectory(prefix="ri-check-") as root:
        subprocess.run([sys.executable, script + ".py"], check=True,
                       env=dict(os.environ, RI_STORAGE_ROOT=root))
PY
