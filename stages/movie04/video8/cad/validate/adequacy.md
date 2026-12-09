| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=2; impacts_csv=2; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=7.0; max_jump_px=21.0; p95_over_r=0.358974358974359; max_over_r=1.0769230769230769 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.5272727272727272; n_valid=232; n_absent=208; n_interp=25; first_valid_s=20.62927; last_valid_s=34.98451 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.8103448275862069; gap_median_mm=7.1925; max_contact_run_s=0.4773999999999816 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=1; rms_median_mm=0.3312; acc_range=[-60.6861, -60.6861] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-60.68609699507844; acc_real_mm_s2=-15535.64083074008; ratio_to_g=1.5836534995657574; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=12.714225219458653; ratio=0.7946390762161658 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=6.176248648306454; ratio=0.6314512614496814 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=0.37509999999998556 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.8124218632794992 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=2; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=3.9646799999999978; min_s=3.9646799999999978; max_s=3.9646799999999978; rate_video_hz=0.25222716587467353 | информационно |
| серии через 1T | N/A | impact_count=2 | нужно >= 3 ударов |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
