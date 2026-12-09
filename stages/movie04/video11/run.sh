#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/pipeline/process_original.py" 11 526 355 17 3.4 1.5 260 30 "$@"
