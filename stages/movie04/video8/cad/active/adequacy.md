| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=13.0; max_jump_px=25.0; p95_over_r=0.6666666666666666; max_over_r=1.2820512820512822 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.8613636363636363; n_valid=379; n_absent=61; n_interp=12; first_valid_s=440.81847; last_valid_s=454.96913 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5514511873350924; gap_median_mm=2.68; max_contact_run_s=1.295799999998735 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=2; rms_median_mm=0.9788; acc_range=[-50.3859, -35.3417] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-42.86382020359776; acc_real_mm_s2=-10973.137972121027; ratio_to_g=1.118566561887974; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.12826301491; ratio=0.945516438431875 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.3624095913630985; ratio=0.8940013353448977 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=0.37509999999963384 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.812421863279675 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=3; e_median=0.78; e_min=0.7173; e_max=1.0403 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.7578949999999907; min_s=0.8458300000000349; max_s=7.37324000000001; rate_video_hz=0.3625953852485332 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
