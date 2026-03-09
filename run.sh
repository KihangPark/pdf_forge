#!/usr/bin/env bash
# Launch PDF Operator using the virtual environment
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "$SCRIPT_DIR/test_env/bin/python3" "$SCRIPT_DIR/src/pdf_forge.py" "$@"
