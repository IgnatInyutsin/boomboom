| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=434; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=434; analysis_n_frames=434 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=21.0; p95_over_r=0.375; max_over_r=1.3125 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.8525345622119815; n_valid=370; n_absent=61; n_interp=3; first_valid_s=30.00643; last_valid_s=44.90593 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.8702702702702703; gap_median_mm=8.986; max_contact_run_s=0.20742000000001326 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=8; rms_median_mm=0.4361; acc_range=[-68.2131, -15.1193] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-43.520936392221; acc_real_mm_s2=-11141.359716408577; ratio_to_g=1.1357145480538815; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.01361891630694; ratio=0.9383511822691838 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.634286553772421; ratio=0.880502941265975 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.664; freq_video_hz=0.6009615384615384; freq_real_hz=9.615384615384615; period_track_s=1.5210800000000972 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.08588942307686459 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=1; e_median=0.4261; e_min=0.4261; e_max=0.4261 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.747399999999999; min_s=1.3240899999999982; max_s=3.3461300000000023; rate_video_hz=0.36398049064570154 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
