| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=450; measurement_impact_rows=4; impacts_csv=4; summary_n_frames=450; analysis_n_frames=450 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=32.0; p95_over_r=0.4; max_over_r=2.1333333333333333 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9977777777777778; n_valid=449; n_absent=0; n_interp=4; first_valid_s=170.00368; last_valid_s=184.98536 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.8173719376391982; gap_median_mm=14.49; max_contact_run_s=0.9343599999997423 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=5; rms_median_mm=0.371; acc_range=[-161.9658, -38.6842] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-53.26255603436786; acc_real_mm_s2=-13635.214344798173; ratio_to_g=1.3899301065033816; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=13.571364084237103; ratio=0.848210255264819 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.0; ball_r_px=15.0; s_required_by_g=4.1697903195101444; ratio=0.7194606371364093 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.434; freq_video_hz=0.697350069735007; freq_real_hz=11.157601115760112; period_track_s=1.5350199999995766 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.0704463040443352 | расхождение <= 10 % |
| e ударов | OK | n_impacts=4; n_e_valid=1; e_median=0.6212; e_min=0.6212; e_max=0.6212 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=4.20535000000001; min_s=1.500159999999994; max_s=4.786319999999989; rate_video_hz=0.23779233595301166 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=4 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
