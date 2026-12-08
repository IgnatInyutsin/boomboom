| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=435; measurement_impact_rows=8; impacts_csv=8; summary_n_frames=435; analysis_n_frames=435 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=7.119; max_jump_px=17.54499999999996; p95_over_r=0.5932499999999999; max_over_r=1.4620833333333298 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=435; n_absent=0; n_interp=24; first_valid_s=120.00662; last_valid_s=134.96866 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7793103448275862; gap_median_mm=6.631; max_contact_run_s=0.344700000000131 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=7; rms_median_mm=0.6053; acc_range=[-67.3381, -29.7856] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-55.51773077005426; acc_real_mm_s2=-8954.454795902051; ratio_to_g=0.9127884603366005; k=12.7 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=12.7; k_traj=13.292866723205885; ratio=1.0466824191500697 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.4; ball_r_px=12.0; s_required_by_g=2.190692304807841; ratio=1.095544086557842 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.758; freq_video_hz=0.5688282138794084; freq_real_hz=7.224118316268487; period_track_s=1.689030000000642 | реально 5.0..15.0 Гц при k=12.7 |
| период: калибровка vs трек | OK | rel_diff=0.03923208191089764 | расхождение <= 10 % |
| e ударов | OK | n_impacts=8; n_e_valid=2; e_median=0.6914; e_min=0.1297; e_max=1.2531 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.5275900000000036; min_s=0.2892999999999972; max_s=3.186569999999989; rate_video_hz=0.6546259140214309 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=8 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
