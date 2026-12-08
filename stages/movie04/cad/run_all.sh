#!/bin/bash
# Полный прогон всех видео этапа movie04 (у каждой папки есть config.json).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
STAGE="$(cd "$HERE/.." && pwd)"

for cfg in "$STAGE"/*/config.json; do
  [ -e "$cfg" ] || continue
  dir="$(dirname "$cfg")"
  echo "===== $(basename "$dir") ====="
  python3 "$HERE/run_video.py" "$dir" "$@"
done
