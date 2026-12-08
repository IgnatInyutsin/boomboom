| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=7; impacts_csv=7; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | FAIL | p95_jump_px=22.50799999999994; max_jump_px=73.63099999999997; p95_over_r=2.2507999999999937; max_over_r=7.3630999999999975 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=440; n_absent=0; n_interp=28; first_valid_s=20.0155; last_valid_s=34.98451 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7568181818181818; gap_median_mm=8.144; max_contact_run_s=1.1593999999999554 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=2; rms_median_mm=0.3903; acc_range=[-14.0141, -1.2143] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | FAIL | acc_video_mm_s2=-7.61419874034286; acc_real_mm_s2=-1949.2348775277721; ratio_to_g=0.1986987642739829; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=35.89404471969902; ratio=2.2433777949811886 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | FAIL | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=0.3973975285479658; ratio=5.03274393101466 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=0.37509999999998556 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.8124218632794992 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=7; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=0.9271599999999989; min_s=0.31851999999999947; max_s=6.642209999999999; rate_video_hz=1.0785624919107826 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=7 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
