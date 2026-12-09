| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=15290; measurement_impact_rows=174; impacts_csv=174; summary_n_frames=15290; analysis_n_frames=15290 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=46.0; p95_over_r=0.3333333333333333; max_over_r=2.5555555555555554 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9917593198168738; n_valid=15164; n_absent=126; n_interp=62; first_valid_s=0.0; last_valid_s=518.40007 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | FAIL | frac_above_2mm=0.5152993932999209; gap_median_mm=2.1525; max_contact_run_s=32.37751999999523 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=154; rms_median_mm=0.54625; acc_range=[-95.3068, -2.4844] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-49.40287568714446; acc_real_mm_s2=-12647.136175908981; ratio_to_g=1.28920858062273; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.091537767514469; ratio=0.8807211104696543 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.641150890241828; ratio=0.7756696744269009 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=2.03; freq_video_hz=0.4926108374384237; freq_real_hz=7.881773399014779; period_track_s=1.9725799999997093 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.028285714285857372 | расхождение <= 10 % |
| e ударов | OK | n_impacts=174; n_e_valid=84; e_median=0.59755; e_min=-0.001; e_max=1.2963 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.9068299999999567; min_s=0.3192200000000014; max_s=16.924049999999966; rate_video_hz=0.5244305994766302 | информационно |
| серии через 1T | OK | selected_series=4; near_miss=1; valid_intervals=30; impact_count=174 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
