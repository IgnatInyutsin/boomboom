| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=450; measurement_impact_rows=0; impacts_csv=0; summary_n_frames=450; analysis_n_frames=450 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=2.0; max_jump_px=18.52600000000001; p95_over_r=0.2; max_over_r=1.8526000000000011 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.4; n_valid=180; n_absent=270; n_interp=49; first_valid_s=3.96668; last_valid_s=12.23338 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | N/A | n_flights=0; rms_median_mm=—; acc_range=[None, None] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | N/A | acc_video_mm_s2=—; acc_real_mm_s2=—; ratio_to_g=—; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | N/A | k=16.0; ratio=— | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | N/A | s_px_per_mm=2.0; ball_r_px=10.0; ratio=— | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7456; freq_video_hz=0.5729; freq_real_hz=9.1664; period_track_s=0.5666100000000052 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | WARN | rel_diff=0.6754067369385856 | расхождение <= 10 % |
| e ударов | N/A | n_impacts=0; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | N/A |  | ударов меньше двух |
| серии через 1T | N/A | impact_count=0 | нужно >= 3 ударов |
| замершие кадры | WARN | freeze_pairs=38 | 0 — OK; повторы учитываются как замирания |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
