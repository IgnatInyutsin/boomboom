| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=2; impacts_csv=2; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=4.0; max_jump_px=11.0; p95_over_r=0.4; max_over_r=1.1 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=440; n_absent=0; n_interp=0; first_valid_s=19.99962; last_valid_s=34.95675 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | N/A | n_flights=0; rms_median_mm=—; acc_range=[None, None] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | N/A | acc_video_mm_s2=—; acc_real_mm_s2=—; ratio_to_g=—; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | N/A | k=16.0; ratio=— | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | N/A | s_px_per_mm=2.0; ball_r_px=10.0; ratio=— | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7125; freq_video_hz=0.5839; freq_real_hz=9.3424; period_track_s=1.6353599999999915 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | OK | rel_diff=0.04504525547445748 | расхождение <= 10 % |
| e ударов | OK | n_impacts=2; n_e_valid=1; e_median=0.7688; e_min=0.7688; e_max=0.7688 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=4.66872; min_s=4.66872; max_s=4.66872; rate_video_hz=0.21419147003889716 | информационно |
| серии через 1T | N/A | impact_count=2 | нужно >= 3 ударов |
| замершие кадры | OK | freeze_pairs=0 | 0 — OK; повторы учитываются как замирания |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: OK**
