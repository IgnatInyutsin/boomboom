| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=15290; measurement_impact_rows=174; impacts_csv=174; summary_n_frames=15290; analysis_n_frames=15290 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.453899999999829; max_jump_px=46.0; p95_over_r=0.30299444444443496; max_over_r=2.5555555555555554 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9947678221059516; n_valid=15210; n_absent=80; n_interp=67; first_valid_s=0.0; last_valid_s=519.96449 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | FAIL | frac_above_2mm=0.5268902038132808; gap_median_mm=2.248; max_contact_run_s=12.68572999999813 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=163; rms_median_mm=0.5373; acc_range=[-105.957, -2.4844] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-49.188099893552305; acc_real_mm_s2=-12592.15357274939; ratio_to_g=1.2836038300458095; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.122269028151495; ratio=0.8826418142594684 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.620973788164914; ratio=0.779056572279246 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=2.03; freq_video_hz=0.4926108374384237; freq_real_hz=7.881773399014779; period_track_s=1.9725799999997093 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.028285714285857372 | расхождение <= 10 % |
| e ударов | OK | n_impacts=174; n_e_valid=81; e_median=0.6113; e_min=-0.0468; e_max=1.2793 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.0011200000000002; min_s=0.3192200000000014; max_s=18.07239999999996; rate_video_hz=0.49972015671224107 | информационно |
| серии через 1T | OK | selected_series=4; near_miss=1; valid_intervals=29; impact_count=174 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
