#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VENV_DIR="${PROJECT_ROOT}/.venv"

cd "${PROJECT_ROOT}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required but was not found."
  exit 1
fi

if [ ! -d "${VENV_DIR}" ]; then
  python3 -m venv "${VENV_DIR}"
fi

PYTHON_BIN="${VENV_DIR}/bin/python"
PIP_BIN="${VENV_DIR}/bin/pip"

"${PYTHON_BIN}" -m pip install --upgrade pip

if [ -f "requirements.txt" ] && "${PYTHON_BIN}" - <<'PY'
from pathlib import Path

contents = Path("requirements.txt").read_text(encoding="utf-8").splitlines()
raise SystemExit(0 if any(line.strip() and not line.lstrip().startswith("#") for line in contents) else 1)
PY
then
  "${PIP_BIN}" install -r "requirements.txt"
else
  echo "No external dependencies listed in requirements.txt."
fi

cat <<EOF
Setup complete.

Virtual environment: ${VENV_DIR}
Use these scripts next:
  ./scripts/run_app.sh
  ./scripts/run_tests.sh
  ./scripts/run_market_server.sh
EOF
