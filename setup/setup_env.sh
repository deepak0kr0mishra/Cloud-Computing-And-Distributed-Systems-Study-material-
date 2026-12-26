#!/usr/bin/env bash
set -euo pipefail

# Resolve repository root regardless of where this script is invoked
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VENV_DIR="${REPO_ROOT}/.venv"
REQ_FILE="${SCRIPT_DIR}/requirements.txt"

echo "============================================================"
echo " NPTEL 106104182 — Lightweight Python Environment Setup"
echo "============================================================"

if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: python3 is not installed. Run: sudo apt install -y python3 python3-venv python3-pip"
    exit 1
fi

PYTHON_VERSION="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "[1/4] Detected Python ${PYTHON_VERSION}"

if [ ! -d "${VENV_DIR}" ]; then
    echo "[2/4] Creating virtual environment at ${VENV_DIR}..."
    python3 -m venv "${VENV_DIR}"
else
    echo "[2/4] Reusing existing virtual environment at ${VENV_DIR}"
fi

echo "[3/4] Upgrading pip and installing minimal dependencies..."
"${VENV_DIR}/bin/python" -m pip install --upgrade pip --quiet
"${VENV_DIR}/bin/python" -m pip install -r "${REQ_FILE}" --quiet

echo "[4/4] Verifying installed packages..."
"${VENV_DIR}/bin/python" -c "
import networkx, numpy, matplotlib
print('  networkx  :', networkx.__version__)
print('  numpy     :', numpy.__version__)
print('  matplotlib:', matplotlib.__version__)
"

echo ""
echo "Setup complete! Activate the environment with:"
echo "  source ${VENV_DIR}/bin/activate"
