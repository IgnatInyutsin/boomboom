| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=6; impacts_csv=6; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.5; max_jump_px=22.5; p95_over_r=0.3333333333333333; max_over_r=1.1538461538461537 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9086859688195991; n_valid=408; n_absent=41; n_interp=0; first_valid_s=241.38913; last_valid_s=254.96831 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5049019607843137; gap_median_mm=2.0484999999999998; max_contact_run_s=1.2009600000005776 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=2; rms_median_mm=0.36955; acc_range=[-41.5577, -34.9873] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-38.27252523065847; acc_real_mm_s2=-9797.766459048567; ratio_to_g=0.9987529519927184; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=16.00998572453784; ratio=1.000624107783615 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=3.8951365127716016; ratio=1.0012486050777558 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.81; freq_video_hz=0.5524861878453039; freq_real_hz=8.839779005524862; period_track_s=2.168400000001043 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.198011049724333 | расхождение <= 10 % |
| e ударов | OK | n_impacts=6; n_e_valid=3; e_median=0.6453; e_min=0.2605; e_max=1.0205 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.2156699999999887; min_s=1.7274799999999857; max_s=4.471650000000011; rate_video_hz=0.45133074871258133 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=2; impact_count=6 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
