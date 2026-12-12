#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 cad/build_height_phase.py
python3 cad/plot_invf2_cosphi.py
python3 cad/plot_heatmap_phase_freq.py
python3 cad/plot_diagnostics.py
python3 cad/plot_phase_scheme.py
python3 cad/plot_e_vs_vrel.py
python3 cad/mode_map.py
python3 cad/plot_mode_map_continuous.py
python3 cad/plot_mode_map_points.py
python3 cad/plot_poincare_return_phase.py
python3 cad/plot_poincare_return_phase_time.py
python3 cad/plot_video9_v_phase.py
python3 cad/plot_video9_poincare_phase.py
python3 cad/plot_poincare_zv_videos.py
python3 cad/plot_poincare_zv_all.py
python3 cad/plot_impact_map_all.py
python3 cad/plot_impact_map_heatmap.py
python3 cad/plot_impact_map_heatmap_by_video.py
python3 cad/plot_mode_map_all_videos_density.py
python3 cad/plot_mode_map_all_videos_heatmap.py
python3 cad/plot_mode_map_stable_freq_heatmap.py
python3 cad/plot_mode_map_stable_plus_segments_heatmap.py
python3 cad/plot_mode_map_stable_plus_segments_density.py
python3 cad/plot_period2_check.py
python3 cad/plot_period2_all_triples.py
python3 cad/plot_phase_step_vs_ravg.py
python3 cad/plot_hist_dphi_ravg1.py
python3 cad/plot_heatmap_ravg_dphi_freq.py
python3 cad/plot_hist_ravg_all_triples.py
python3 cad/plot_heatmap_hist_ravg_freq.py
echo "movie06: готово"
