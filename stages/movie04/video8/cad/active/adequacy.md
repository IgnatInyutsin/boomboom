| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=6; impacts_csv=6; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=10.02789999999999; max_jump_px=26.0; p95_over_r=1.002789999999999; max_over_r=2.6 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=440; n_absent=0; n_interp=70; first_valid_s=100.00933; last_valid_s=114.97833 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6363636363636364; gap_median_mm=4.606; max_contact_run_s=0.6819999999999027 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=2; rms_median_mm=0.9209; acc_range=[-175.6866, -15.7357] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | FAIL | acc_video_mm_s2=-95.71115027931957; acc_real_mm_s2=-24502.05447150581; ratio_to_g=2.4976610062697056; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=10.12402562729979; ratio=0.6327516017062369 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | FAIL | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=4.995322012539411; ratio=0.4003745894618082 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=1.9436999999997226 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.028004200630233227 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=6; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.006140000000002; min_s=1.364539999999991; max_s=3.0759100000000075; rate_video_hz=0.49846969802705643 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=6 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
