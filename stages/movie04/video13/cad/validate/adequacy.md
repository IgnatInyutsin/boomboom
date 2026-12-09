| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=434; measurement_impact_rows=6; impacts_csv=6; summary_n_frames=434; analysis_n_frames=434 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=13.442999999999953; max_jump_px=44.12099999999998; p95_over_r=0.8401874999999971; max_over_r=2.757562499999999 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=434; n_absent=0; n_interp=34; first_valid_s=20.01581; last_valid_s=34.98445 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.8824884792626728; gap_median_mm=21.006; max_contact_run_s=0.3456999999999866 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.2; acc_range=[-51.586, -0.3826] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-27.406949805102848; acc_real_mm_s2=-7016.179150106329; ratio_to_g=0.7152068450669041; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=18.919260257198037; ratio=1.1824537660748773 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=2.288661904214093; ratio=1.3981969089046609 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.664; freq_video_hz=0.6009615384615384; freq_real_hz=9.615384615384615; period_track_s=1.6593599999999356 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.0027884615385002226 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=6; n_e_valid=1; e_median=-0.032; e_min=-0.032; e_max=-0.032 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8047499999999985; min_s=0.7966499999999961; max_s=2.9677100000000003; rate_video_hz=0.5540933647319578 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=2; impact_count=6 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
