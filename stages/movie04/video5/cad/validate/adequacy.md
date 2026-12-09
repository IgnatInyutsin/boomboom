| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=432; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=432; analysis_n_frames=432 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=15.0; max_jump_px=62.0; p95_over_r=0.7692307692307693; max_over_r=3.1794871794871793 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=432; n_absent=0; n_interp=6; first_valid_s=45.00448; last_valid_s=59.99438 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7060185185185185; gap_median_mm=8.1625; max_contact_run_s=1.0086199999999366 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.28195000000000003; acc_range=[-56.8178, -3.2656] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-28.380795244554566; acc_real_mm_s2=-7265.483582605969; ratio_to_g=0.740620140938427; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=18.591833589134815; ratio=1.161989599320926 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=2.8884185496598653; ratio=1.3502198289300062 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.66944; freq_video_hz=0.5990032585777266; freq_real_hz=9.584052137243626; period_track_s=1.669439999999895 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=6.2911574018557e-14 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=1; e_median=0.5974; e_min=0.5974; e_max=0.5974 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.96265; min_s=0.4192299999999989; max_s=7.793219999999998; rate_video_hz=0.5095151962907294 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
