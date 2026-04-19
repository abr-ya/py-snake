#!/usr/bin/env bash
# Creates .venv in the project root and installs dependencies from requirements.txt
#
# If venv creation fails with "ensurepip is not available", on Debian/Ubuntu run:
#   sudo apt install python3-venv
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
# shellcheck source=/dev/null
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo "Done. Activate with: source .venv/bin/activate"
echo "Run the game: python main.py"
