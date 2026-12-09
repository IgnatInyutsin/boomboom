| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=7; impacts_csv=7; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=4.6812499999999915; max_jump_px=9.0; p95_over_r=0.31208333333333277; max_over_r=0.6 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9977728285077951; n_valid=448; n_absent=0; n_interp=11; first_valid_s=20.02006; last_valid_s=34.96837 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6830357142857143; gap_median_mm=6.2555; max_contact_run_s=0.7675099999999517 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.27365; acc_range=[-68.9311, -35.6674] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-43.76419578267926; acc_real_mm_s2=-11203.63412036589; ratio_to_g=1.1420626014644129; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.971834839309631; ratio=0.9357396774568519 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.0; ball_r_px=15.0; s_required_by_g=3.426187804393239; ratio=0.8756087439670533 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.434; freq_video_hz=0.697350069735007; freq_real_hz=11.157601115760112; period_track_s=1.4682799999999077 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.023905160390451687 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=7; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.5635000000000012; min_s=1.46096; max_s=3.0406699999999987; rate_video_hz=0.6395906619763346 | информационно |
| серии через 1T | OK | selected_series=2; near_miss=0; valid_intervals=4; impact_count=7 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
