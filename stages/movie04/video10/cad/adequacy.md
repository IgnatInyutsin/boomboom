| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=7972; measurement_impact_rows=97; impacts_csv=97; summary_n_frames=7972; analysis_n_frames=7972 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=15.131100000000016; max_jump_px=62.797000000000025; p95_over_r=0.945693750000001; max_over_r=3.9248125000000016 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9138233818364275; n_valid=7285; n_absent=687; n_interp=869; first_valid_s=20.01845; last_valid_s=285.96354 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7455044612216885; gap_median_mm=9.071; max_contact_run_s=1.6680000000008022 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=59; rms_median_mm=0.3083; acc_range=[-105.7969, -1.5549] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-49.57825864205163; acc_real_mm_s2=-12692.034212365217; ratio_to_g=1.293785342748748; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.066591297716224; ratio=0.879161956107264 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=4.140113096795994; ratio=0.7729257450663508 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.81; freq_video_hz=0.5524861878453039; freq_real_hz=8.839779005524862; period_track_s=1.9682400000009466 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.08742541436516382 | расхождение <= 10 % |
| e ударов | OK | n_impacts=97; n_e_valid=44; e_median=0.76505; e_min=-0.0101; e_max=1.2665 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8051900000000103; min_s=0.25316000000000827; max_s=24.660509999999988; rate_video_hz=0.5539583090976542 | информационно |
| серии через 1T | OK | selected_series=4; near_miss=0; valid_intervals=16; impact_count=97 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
