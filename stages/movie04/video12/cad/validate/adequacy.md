| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=444; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=444; analysis_n_frames=444 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=15.866499999999924; max_jump_px=47.164999999999964; p95_over_r=0.9916562499999952; max_over_r=2.9478124999999977 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=444; n_absent=0; n_interp=98; first_valid_s=20.00713; last_valid_s=34.97869 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7162162162162162; gap_median_mm=9.229; max_contact_run_s=1.047799999999981 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=3; rms_median_mm=0.2896; acc_range=[-32.0863, -29.6726] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-31.278358692417136; acc_real_mm_s2=-8007.259825258787; ratio_to_g=0.8162344368255644; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=17.709753887075653; ratio=1.1068596179422283 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=2.6119501978418063; ratio=1.2251382138312155 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.78; freq_video_hz=0.5617977528089888; freq_real_hz=8.98876404494382; period_track_s=1.5209999999999724 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.14550561797754363 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=5; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.988900000000001; min_s=0.6551899999999975; max_s=6.188270000000003; rate_video_hz=0.5027904872039819 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
