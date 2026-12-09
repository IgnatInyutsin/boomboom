| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=13490; measurement_impact_rows=135; impacts_csv=135; summary_n_frames=13490; analysis_n_frames=13490 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=7.0; max_jump_px=34.0; p95_over_r=0.358974358974359; max_over_r=1.7435897435897436 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.7609340252038547; n_valid=10265; n_absent=3167; n_interp=479; first_valid_s=20.62927; last_valid_s=479.96293 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5755479785679494; gap_median_mm=2.796; max_contact_run_s=1.5685999999997762 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=89; rms_median_mm=0.5092; acc_range=[-99.4375, -2.5688] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-43.24636251996741; acc_real_mm_s2=-11071.068805111658; ratio_to_g=1.1285493175445114; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.061204709325201; ratio=0.9413252943328251 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.401342338423595; ratio=0.8860933097507798 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=2.080099999999703 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.040206030904487246 | расхождение <= 10 % |
| e ударов | OK | n_impacts=135; n_e_valid=58; e_median=0.32505; e_min=-0.0172; e_max=1.2893 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.931679999999993; min_s=0.25000999999998896; max_s=20.622239999999977; rate_video_hz=0.5176840884618589 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=1; valid_intervals=17; impact_count=135 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: OK**
