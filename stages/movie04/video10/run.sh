#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/pipeline/process_original.py" 10 286 355 19.5 3.9 1.81 260 30 "$@"
