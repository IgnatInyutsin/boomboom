#!/bin/bash
# Основной прогон video3: трек кромки одной линией + ректификация наклона.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/../cad/run_tilted.py" "$DIR" "$@"
