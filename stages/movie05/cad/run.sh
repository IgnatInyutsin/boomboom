#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 cad/plot_phase_vs_freq.py
python3 cad/plot_phase_vs_freq_folded.py
python3 cad/plot_phase_vs_freq_linearized.py
python3 cad/filter_velocity_and_plot.py
python3 cad/plot_e_vs_approach.py
