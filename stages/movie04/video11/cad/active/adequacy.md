| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=1; impacts_csv=1; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=1.0; max_jump_px=2.0; p95_over_r=0.0625; max_over_r=0.125 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=449; n_absent=0; n_interp=0; first_valid_s=426.02947; last_valid_s=440.98373 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7683741648106904; gap_median_mm=7.718; max_contact_run_s=0.3338000000002239 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | N/A | n_flights=0; rms_median_mm=—; acc_range=[None, None] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | N/A | acc_video_mm_s2=—; acc_real_mm_s2=—; ratio_to_g=—; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | N/A | k=16.0; ratio=— | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | N/A | s_px_per_mm=3.2; ball_r_px=16.0; ratio=— | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.867; freq_video_hz=0.5356186395286556; freq_real_hz=8.56989823245849; period_track_s=1.869280000001254 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.0012212104987969715 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=1; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | N/A |  | ударов меньше двух |
| серии через 1T | N/A | impact_count=1 | нужно >= 3 ударов |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
