| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=444; measurement_impact_rows=4; impacts_csv=4; summary_n_frames=444; analysis_n_frames=444 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=19.0; p95_over_r=0.2777777777777778; max_over_r=1.0555555555555556 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9414414414414415; n_valid=418; n_absent=26; n_interp=10; first_valid_s=20.10852; last_valid_s=34.97869 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.507177033492823; gap_median_mm=2.105; max_contact_run_s=1.318199999999976 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=5; rms_median_mm=0.7093; acc_range=[-46.3797, -23.5028] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-33.50747443688433; acc_real_mm_s2=-8577.913455842388; ratio_to_g=0.8744050413702741; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=17.110537649888215; ratio=1.0694086031180134 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=3.1478581489329867; ratio=1.1436347604228208 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.78; freq_video_hz=0.5617977528089888; freq_real_hz=8.98876404494382; period_track_s=1.5209999999999724 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.14550561797754363 | расхождение <= 10 % |
| e ударов | OK | n_impacts=4; n_e_valid=2; e_median=0.766; e_min=0.5138; e_max=1.0182 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=4.952170000000002; min_s=1.3504700000000014; max_s=5.296060000000001; rate_video_hz=0.2019316784359179 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=4 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
