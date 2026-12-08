#!/bin/bash
# Полный прогон всех видео этапа movie04 (у каждой папки есть config.json).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
STAGE="$(cd "$HERE/.." && pwd)"

for cfg in "$STAGE"/*/config.json; do
  [ -e "$cfg" ] || continue
  dir="$(dirname "$cfg")"
  echo "===== $(basename "$dir") ====="
  if python3 -c "import json,sys; c=json.load(open(sys.argv[1])); sys.exit(0 if c.get('tilt',{}).get('enabled') else 1)" "$cfg"; then
    python3 "$HERE/run_tilted.py" "$dir" "$@"
  else
    python3 "$HERE/run_video.py" "$dir" "$@"
  fi
done
