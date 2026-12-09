| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=2; impacts_csv=2; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=7.0; max_jump_px=25.0; p95_over_r=0.358974358974359; max_over_r=1.2820512820512822 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=440; n_absent=0; n_interp=0; first_valid_s=100.00933; last_valid_s=114.97833 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.625; gap_median_mm=3.686; max_contact_run_s=0.8865999999998735 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=4; rms_median_mm=0.9039999999999999; acc_range=[-53.1712, -16.6088] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-46.403151287038895; acc_real_mm_s2=-11879.206729481957; ratio_to_g=1.21092831085443; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.53987812444001; ratio=0.9087423827775006 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.722620412332277; ratio=0.8258127182561295 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=1.9095999999997275 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.045056758513913345 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=2; n_e_valid=1; e_median=1.1042; e_min=1.1042; e_max=1.1042 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.772599999999997; min_s=1.772599999999997; max_s=1.772599999999997; rate_video_hz=0.5641430666817114 | информационно |
| серии через 1T | N/A | impact_count=2 | нужно >= 3 ударов |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
