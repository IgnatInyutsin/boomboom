| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=434; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=434; analysis_n_frames=434 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=16.159399999999998; max_jump_px=46.846000000000004; p95_over_r=1.0099624999999999; max_over_r=2.9278750000000002 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=434; n_absent=0; n_interp=76; first_valid_s=305.00772; last_valid_s=319.97636 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7419354838709677; gap_median_mm=8.904; max_contact_run_s=1.3827999999989515 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=7; rms_median_mm=0.6243; acc_range=[-55.9678, -1.292] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-34.78769296288066; acc_real_mm_s2=-8905.64939849745; ratio_to_g=0.9078133943422476; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=16.792744857444532; ratio=1.0495465535902833 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=2.9050028618951926; ratio=1.1015479681532412 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.664; freq_video_hz=0.6009615384615384; freq_real_hz=9.615384615384615; period_track_s=1.5556499999988205 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.0651141826930165 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=5; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=3.1517800000000022; min_s=0.7932999999999879; max_s=5.762699999999995; rate_video_hz=0.31728102849818174 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
