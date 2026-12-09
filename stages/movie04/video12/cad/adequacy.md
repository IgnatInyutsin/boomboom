| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=8847; measurement_impact_rows=121; impacts_csv=121; summary_n_frames=8847; analysis_n_frames=8847 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=14.509250000000023; max_jump_px=55.942999999999984; p95_over_r=0.9068281250000014; max_over_r=3.496437499999999 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=8847; n_absent=0; n_interp=1681; first_valid_s=20.00713; last_valid_s=318.96508 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7418333898496665; gap_median_mm=7.718; max_contact_run_s=1.4871999999993477 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=127; rms_median_mm=0.2828; acc_range=[-102.9973, -0.0] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-45.81947892674456; acc_real_mm_s2=-11729.786605246607; ratio_to_g=1.1956969016561272; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.632193330973346; ratio=0.9145120831858341 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.826230085299607; ratio=0.8363323502928939 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.78; freq_video_hz=0.5617977528089888; freq_real_hz=8.98876404494382; period_track_s=1.7575999999992291 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.012584269663354446 | расхождение <= 10 % |
| e ударов | OK | n_impacts=121; n_e_valid=35; e_median=0.6325; e_min=-0.006; e_max=1.2371 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8988750000000039; min_s=0.29944000000000415; max_s=8.608650000000011; rate_video_hz=0.526627608452372 | информационно |
| серии через 1T | OK | selected_series=2; near_miss=1; valid_intervals=28; impact_count=121 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: OK**
