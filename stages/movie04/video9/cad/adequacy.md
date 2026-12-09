| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=14385; measurement_impact_rows=126; impacts_csv=126; summary_n_frames=14385; analysis_n_frames=14385 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=15.790649999999987; max_jump_px=67.30999999999995; p95_over_r=1.0527099999999991; max_over_r=4.487333333333329 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9990267639902677; n_valid=14371; n_absent=0; n_interp=1958; first_valid_s=20.02006; last_valid_s=499.96763 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.7336302275415768; gap_median_mm=13.217; max_contact_run_s=2.0021999999994478 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=140; rms_median_mm=0.2367; acc_range=[-139.3521, -0.2742] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-31.02534301996502; acc_real_mm_s2=-7942.487813111045; ratio_to_g=0.8096317852304837; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=17.78181992160317; ratio=1.111363745100198 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.0; ball_r_px=15.0; s_required_by_g=2.428895355691451; ratio=1.2351293739231382 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.434; freq_video_hz=0.697350069735007; freq_real_hz=11.157601115760112; period_track_s=1.7018699999995306 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.18679916317958903 | расхождение <= 10 % |
| e ударов | OK | n_impacts=126; n_e_valid=27; e_median=0.4232; e_min=-0.0221; e_max=1.257 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.6666699999999999; min_s=0.2773200000000031; max_s=59.26526000000001; rate_video_hz=0.5999988000024 | информационно |
| серии через 1T | OK | selected_series=5; near_miss=0; valid_intervals=30; impact_count=126 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
