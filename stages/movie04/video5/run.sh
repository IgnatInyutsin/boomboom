#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/pipeline/run_tilted.py" "$DIR" --only tilt,full,validate,active,reports "$@"
