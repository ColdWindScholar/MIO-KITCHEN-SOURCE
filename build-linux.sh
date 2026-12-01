#!/bin/sh
set -eu
APP_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$APP_DIR"

if [ "$(uname -s)" != Linux ]; then
    echo "Este script gera somente a build Linux." >&2
    exit 1
fi

PYTHON="$APP_DIR/.venv/bin/python"
if [ ! -x "$PYTHON" ]; then
    echo "Crie .venv e instale as dependências do projeto antes do build." >&2
    exit 1
fi

"$PYTHON" - <<'PY'
from build import Builder

Builder().build(run_tests=False)
PY
