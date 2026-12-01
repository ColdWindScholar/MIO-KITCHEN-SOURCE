#!/bin/sh
set -eu

APP_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$APP_DIR"

if [ -x "$APP_DIR/.venv/bin/python" ]; then
    PYTHON="$APP_DIR/.venv/bin/python"
else
    PYTHON=$(command -v python3 || true)
fi

if [ -z "$PYTHON" ]; then
    echo "MIO Kitchen requer Python 3.9 ou mais recente." >&2
    exit 127
fi

exec "$PYTHON" "$APP_DIR/tool.py" "$@"
