| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=14385; measurement_impact_rows=70; impacts_csv=70; summary_n_frames=14385; analysis_n_frames=14385 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=20.0; p95_over_r=0.3125; max_over_r=1.25 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.7993048314216198; n_valid=11498; n_absent=2887; n_interp=315; first_valid_s=20.02006; last_valid_s=499.96763 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.714646025395721; gap_median_mm=10.163499999999999; max_contact_run_s=1.3347999999996318 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=192; rms_median_mm=0.2079; acc_range=[-83.6823, -9.4235] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-43.27169392598837; acc_real_mm_s2=-11077.553645053024; ratio_to_g=1.1292103613713582; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.0567956221206; ratio=0.9410497263825375 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.6134731563883467; ratio=0.8855745875246487 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.434; freq_video_hz=0.697350069735007; freq_real_hz=11.157601115760112; period_track_s=1.7018699999995306 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.18679916317958903 | расхождение <= 10 % |
| e ударов | OK | n_impacts=70; n_e_valid=19; e_median=0.8543; e_min=0.0804; e_max=1.2399 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=3.6601499999999874; min_s=1.3851600000000417; max_s=67.29744; rate_video_hz=0.2732128464680419 | информационно |
| серии через 1T | OK | selected_series=4; near_miss=0; valid_intervals=18; impact_count=70 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
