#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/pipeline/process_original.py" 12 319 416 16 3.2 1.78 300 30 "$@"
