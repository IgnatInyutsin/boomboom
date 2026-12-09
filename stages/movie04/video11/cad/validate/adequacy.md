| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=14.830900000000053; max_jump_px=47.37699999999995; p95_over_r=0.9269312500000033; max_over_r=2.961062499999997 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=449; n_absent=0; n_interp=103; first_valid_s=20.02803; last_valid_s=34.98228 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6859688195991092; gap_median_mm=8.997; max_contact_run_s=1.301820000000042 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=3; rms_median_mm=0.2529; acc_range=[-61.243, -39.2549] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-44.21583337949146; acc_real_mm_s2=-11319.253345149813; ratio_to_g=1.1538484551630799; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.895174526003467; ratio=0.9309484078752167 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.692315056521856; ratio=0.8666649381254009 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.867; freq_video_hz=0.5356186395286556; freq_real_hz=8.56989823245849; period_track_s=2.16970000000007 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.1621317621853615 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=5; n_e_valid=4; e_median=0.14545; e_min=-0.0141; e_max=0.8782 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8993099999999998; min_s=1.6711600000000004; max_s=2.478439999999999; rate_video_hz=0.5265069946454239 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
