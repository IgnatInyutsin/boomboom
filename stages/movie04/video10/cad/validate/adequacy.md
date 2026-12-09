| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=450; measurement_impact_rows=1; impacts_csv=1; summary_n_frames=450; analysis_n_frames=450 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.375; max_jump_px=21.0; p95_over_r=0.27564102564102566; max_over_r=1.0769230769230769 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9533333333333334; n_valid=429; n_absent=21; n_interp=0; first_valid_s=20.01845; last_valid_s=34.99892 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6899766899766899; gap_median_mm=6.812; max_contact_run_s=0.600480000000033 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=2; rms_median_mm=0.47385; acc_range=[-39.4744, -39.4417] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-39.458066542368314; acc_real_mm_s2=-10101.265034846288; ratio_to_g=1.029690625366594; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.767636641484145; ratio=0.9854772900927591 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.015793438929717; ratio=0.971165489288568 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.81; freq_video_hz=0.5524861878453039; freq_real_hz=8.839779005524862; period_track_s=1.8348000000001008 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.013701657458619194 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=1; n_e_valid=1; e_median=0.0232; e_min=0.0232; e_max=0.0232 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | N/A |  | ударов меньше двух |
| серии через 1T | N/A | impact_count=1 | нужно >= 3 ударов |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
