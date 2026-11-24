#!/bin/sh
cd "$(dirname "$0")" || exit 1
if [ -x .venv/bin/python ]; then
    exec .venv/bin/python -m src "$@"
fi
exec "${PYTHON_EXE:-python3}" -m src "$@"
