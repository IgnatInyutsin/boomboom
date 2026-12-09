| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=434; measurement_impact_rows=3; impacts_csv=3; summary_n_frames=434; analysis_n_frames=434 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=12.0; p95_over_r=0.3125; max_over_r=0.75 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.8317972350230415; n_valid=361; n_absent=71; n_interp=6; first_valid_s=20.01581; last_valid_s=34.98445 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6952908587257618; gap_median_mm=5.963; max_contact_run_s=1.1753799999999544 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=7; rms_median_mm=0.1426; acc_range=[-67.6024, -5.5304] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-39.11115371202065; acc_real_mm_s2=-10012.455350277287; ratio_to_g=1.0206376503850445; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.83741110258668; ratio=0.9898381939116675 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.2660404812321424; ratio=0.979779650126312 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.664; freq_video_hz=0.6009615384615384; freq_real_hz=9.615384615384615; period_track_s=1.6593599999999356 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.0027884615385002226 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=3; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=4.148835; min_s=2.9648000000000003; max_s=5.33287; rate_video_hz=0.24103151848651488 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=3 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
