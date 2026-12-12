#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 cad/build_phase_hist_by_freq.py
python3 cad/plot_heatmap_phase_freq.py
python3 cad/plot_linearized_two_ols.py
python3 cad/plot_abs_phase_vs_invf.py
python3 cad/phase_velocity_check.py
python3 cad/table_harmonics.py
python3 cad/raw_edge_audit.py
python3 cad/raw_theory_check.py
python3 cad/raw_dt1t_theory.py
python3 cad/plot_e_vs_vrel_table_dir.py
python3 cad/raw_harmonics_r2.py
