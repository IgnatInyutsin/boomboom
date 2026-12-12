#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 cad/build_fragments.py 2>&1 | tee cad/run.log
python3 cad/plot_phase_vs_freq_fragments.py 2>&1 | tee -a cad/run.log
