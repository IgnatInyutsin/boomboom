| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=1; impacts_csv=1; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=12.874899999999986; max_jump_px=34.5; p95_over_r=0.6602512820512814; max_over_r=1.7692307692307692 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=440; n_absent=0; n_interp=10; first_valid_s=20.0155; last_valid_s=34.98451 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5568181818181818; gap_median_mm=3.121; max_contact_run_s=1.2616999999999514 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=1; rms_median_mm=1.4391; acc_range=[-37.015, -37.015] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-37.015035246940286; acc_real_mm_s2=-9475.849023216713; ratio_to_g=0.9659377189823357; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=16.27966335979644; ratio=1.0174789599872776 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=3.767157104031109; ratio=1.035263434016792 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=2.045999999999921 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.023153473020913726 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=1; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | N/A |  | ударов меньше двух |
| серии через 1T | N/A | impact_count=1 | нужно >= 3 ударов |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
