| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=13490; measurement_impact_rows=132; impacts_csv=132; summary_n_frames=13490; analysis_n_frames=13490 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=13.5; max_jump_px=59.0; p95_over_r=0.6923076923076923; max_over_r=3.0256410256410255 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=13490; n_absent=0; n_interp=26; first_valid_s=20.0155; last_valid_s=479.96293 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | FAIL | frac_above_2mm=0.5554484803558192; gap_median_mm=2.8215; max_contact_run_s=3.3758999999995183 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=66; rms_median_mm=0.7603; acc_range=[-120.4538, -1.1063] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-42.42064187595636; acc_real_mm_s2=-10859.684320244829; ratio_to_g=1.1070014597599214; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.207081933820659; ratio=0.9504426208637912 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.317305693063693; ratio=0.9033411755544323 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=2.011899999999713 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.006100915137127011 | расхождение <= 10 % |
| e ударов | OK | n_impacts=132; n_e_valid=74; e_median=0.4051; e_min=-0.0304; e_max=1.2792 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.031279999999981; min_s=0.2694700000000054; max_s=15.41351000000003; rate_video_hz=0.4923004214091653 | информационно |
| серии через 1T | OK | selected_series=4; near_miss=0; valid_intervals=26; impact_count=132 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
