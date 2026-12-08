| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=8671; measurement_impact_rows=94; impacts_csv=94; summary_n_frames=8671; analysis_n_frames=8671 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | FAIL | p95_jump_px=5.360749999999996; max_jump_px=127.0; p95_over_r=0.4873409090909087; max_over_r=11.545454545454545 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.8725637181409296; n_valid=7566; n_absent=1099; n_interp=1091; first_valid_s=13.46285; last_valid_s=297.00489 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=81; rms_median_mm=0.633; acc_range=[-198.9413, -5.3221] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-48.42672204752499; acc_real_mm_s2=-12397.240844166397; ratio_to_g=1.2637350503737408; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.23285310620423; ratio=0.8895533191377644 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.2; ball_r_px=11.0; s_required_by_g=2.78021711082223; ratio=0.7913051075890132 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.763; freq_video_hz=0.567; freq_real_hz=9.072; period_track_s=2.158379999999312 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | WARN | rel_diff=0.2242654566076642 | расхождение <= 10 % |
| e ударов | OK | n_impacts=94; n_e_valid=34; e_median=0.5312; e_min=0.0298; e_max=1.2101 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8641900000000078; min_s=0.279049999999998; max_s=20.919439999999998; rate_video_hz=0.5364260080785734 | информационно |
| серии через 1T | OK | selected_series=3; near_miss=0; valid_intervals=15; impact_count=94 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
