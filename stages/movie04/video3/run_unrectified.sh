#!/bin/bash
# Старый прогон без ректификации наклона (для сравнения).
# ВНИМАНИЕ: перезаписывает cad/table.csv, ball.csv и отчёты основного прогона.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$DIR/../cad/run_video.py" "$DIR" "$@"
