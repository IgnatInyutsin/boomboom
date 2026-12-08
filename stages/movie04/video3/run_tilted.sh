#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/../cad/run_tilted.py" "$DIR" "$@"
