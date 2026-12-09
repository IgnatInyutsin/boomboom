#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/pipeline/process_original.py" 9 500 430 15 3.0 1.434 260 30 "$@"
