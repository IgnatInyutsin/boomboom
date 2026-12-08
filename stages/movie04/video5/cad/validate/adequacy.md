| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=432; measurement_impact_rows=4; impacts_csv=4; summary_n_frames=432; analysis_n_frames=432 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=14.437000000000012; max_jump_px=47.27600000000001; p95_over_r=1.2030833333333344; max_over_r=3.9396666666666675 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=432; n_absent=0; n_interp=19; first_valid_s=45.00448; last_valid_s=59.99438 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6736111111111112; gap_median_mm=8.533; max_contact_run_s=1.286859999999919 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=5; rms_median_mm=1.1292; acc_range=[-196.9493, -22.0801] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-56.681410690318906; acc_real_mm_s2=-9142.144730241534; ratio_to_g=0.9319209714823175; k=12.7 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=12.7; k_traj=13.155706576545873; ratio=1.0358824076020372 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.4; ball_r_px=12.0; s_required_by_g=2.2366103315575616; ratio=1.0730523623793933 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.66944; freq_video_hz=0.5990032585777266; freq_real_hz=7.607341383937127; period_track_s=1.669439999999895 | реально 5.0..15.0 Гц при k=12.7 |
| период: калибровка vs трек | OK | rel_diff=6.2911574018557e-14 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=4; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.1420200000000023; min_s=0.33757999999999555; max_s=9.604590000000002; rate_video_hz=0.4668490490284866 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=4 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
