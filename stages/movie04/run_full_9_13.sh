#!/bin/bash
set -u
ROOT="/home/ignat/projects/boomboom/stages/movie04"
LOG="/tmp/run_full_9_13.log"
echo "start $(date)" > "$LOG"
for N in 9 10 11 12 13; do
  echo "wait tilt v$N $(date)" >> "$LOG"
  while [ ! -s "$ROOT/video$N/cad/tilt.json" ] || ! grep -q '"rectified"' "$ROOT/video$N/cad/tilt.json" || [ ! -s "$ROOT/video$N/cad/rectified.mp4" ]; do sleep 20; done
done
echo "all tilts ready $(date)" >> "$LOG"
for N in 9 10 11 12 13; do
  echo "=== full v$N $(date) ===" >> "$LOG"
  cd "$ROOT/video$N" || exit 1
  python3 pipeline/run_tilted.py . --only full,validate,active,reports --skip-tilt --force-report >> "$LOG" 2>&1
  rc=$?
  echo "=== done v$N rc=$rc $(date) ===" >> "$LOG"
done
echo "all done $(date)" >> "$LOG"
