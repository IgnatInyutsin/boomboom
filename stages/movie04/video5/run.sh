#!/bin/bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
python3 "$DIR/pipeline/run_video.py" "$DIR" --only calib
exec python3 "$DIR/pipeline/run_tilted.py" "$DIR" --only tilt,full,validate,active,reports "$@"
