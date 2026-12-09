| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=442; measurement_impact_rows=4; impacts_csv=4; summary_n_frames=442; analysis_n_frames=442 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=4.0; max_jump_px=21.0; p95_over_r=0.2222222222222222; max_over_r=1.1666666666666667 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=442; n_absent=0; n_interp=4; first_valid_s=500.00117; last_valid_s=514.99917 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.4502262443438914; gap_median_mm=1.432; max_contact_run_s=1.3603999999986627 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=5; rms_median_mm=0.4549; acc_range=[-53.2155, -43.8344] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-47.18695493385983; acc_real_mm_s2=-12079.860463068117; ratio_to_g=1.2313823102006236; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.418614398115794; ratio=0.9011633998822371 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.432976316722245; ratio=0.8120954732873128 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=2.03; freq_video_hz=0.4926108374384237; freq_real_hz=7.881773399014779; period_track_s=1.9725799999980609 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.02828571428666942 | расхождение <= 10 % |
| e ударов | OK | n_impacts=4; n_e_valid=1; e_median=0.5457; e_min=0.5457; e_max=0.5457 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.636480000000006; min_s=0.4773999999999887; max_s=3.120200000000011; rate_video_hz=0.37929360359266817 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=4 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
