| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=15158; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=15158; analysis_n_frames=15158 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=2.0; max_jump_px=70.0; p95_over_r=0.125; max_over_r=4.375 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=15158; n_absent=0; n_interp=379; first_valid_s=20.02803; last_valid_s=525.96932 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | FAIL | frac_above_2mm=0.5690064652328803; gap_median_mm=3.6275; max_contact_run_s=13.251859999999017 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=15; rms_median_mm=0.152; acc_range=[-7.1687, -0.0037] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | FAIL | acc_video_mm_s2=-0.3809689868027163; acc_real_mm_s2=-97.52806062149537; ratio_to_g=0.009941698330427663; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=160.46846276681367; ratio=10.029278922925855 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | FAIL | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=0.03181343465736852; ratio=100.58643571384478 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.867; freq_video_hz=0.5356186395286556; freq_real_hz=8.56989823245849; period_track_s=1.9026599999998588 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.019100160685516232 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=4; e_median=0.475; e_min=0.2225; e_max=0.9476 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=102.812745; min_s=0.2966300000000075; max_s=123.58251999999999; rate_video_hz=0.009726420591143637 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
