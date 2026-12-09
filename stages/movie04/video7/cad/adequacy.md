| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=15291; measurement_impact_rows=165; impacts_csv=165; summary_n_frames=15291; analysis_n_frames=15291 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=7.0; max_jump_px=66.0; p95_over_r=0.3888888888888889; max_over_r=3.6666666666666665 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.99182525668694; n_valid=15166; n_absent=124; n_interp=163; first_valid_s=0.0; last_valid_s=519.9985 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.636753263879731; gap_median_mm=6.025; max_contact_run_s=2.1426299999996843 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=213; rms_median_mm=0.3402; acc_range=[-92.2248, -3.1957] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-44.5435916051635; acc_real_mm_s2=-11403.159450921856; ratio_to_g=1.1624015750175185; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.840272915731934; ratio=0.9275170572332458 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.184645670063067; ratio=0.8602878914586202 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=2.03; freq_video_hz=0.4926108374384237; freq_real_hz=7.881773399014779; period_track_s=0.3741099999999449 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.8157093596059385 | расхождение <= 10 % |
| e ударов | OK | n_impacts=165; n_e_valid=82; e_median=0.5743; e_min=-0.035; e_max=1.2831 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.0960350000000147; min_s=0.25793000000000177; max_s=15.748540000000006; rate_video_hz=0.4770912699453935 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=17; impact_count=165 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
