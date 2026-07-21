#!/usr/bin/env bash
# One-shot setup on a fresh clone. Safe to re-run.
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==> tradebot bootstrap"
echo "    cwd: $(pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 not found. Install Python 3.10+ first (see docs/setup.md)."
  exit 1
fi

PY_VER=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "    python: $(python3 --version)"

# Prefer 3.10–3.12 if available (3.13/3.14 can work; pin if deps fail)
if command -v python3.12 >/dev/null 2>&1; then
  PY=python3.12
elif command -v python3.11 >/dev/null 2>&1; then
  PY=python3.11
else
  PY=python3
fi
echo "    using: $($PY --version)"

if [ ! -d .venv ]; then
  echo "==> creating .venv"
  $PY -m venv .venv
else
  echo "==> reusing existing .venv"
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> upgrading pip"
python -m pip install -U pip setuptools wheel -q

echo "==> installing tradebot (editable + dev extras)"
pip install -e ".[dev]" -q

if [ ! -f config.yaml ]; then
  echo "==> creating config.yaml from example"
  cp config.example.yaml config.yaml
fi

mkdir -p data reports

echo "==> running offline tests"
pytest -m "not network" -q

echo ""
echo "OK — setup complete."
echo ""
echo "Next (every new terminal):"
echo "  source .venv/bin/activate"
echo "  tradebot analyze AAPL"
echo ""
echo "Full guide: docs/README.md"
echo "Math concepts: docs/math-concepts.md"
