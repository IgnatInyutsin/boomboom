| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=443; measurement_impact_rows=8; impacts_csv=8; summary_n_frames=443; analysis_n_frames=443 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=4.0; max_jump_px=29.0; p95_over_r=0.2222222222222222; max_over_r=1.6111111111111112 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9232505643340858; n_valid=409; n_absent=34; n_interp=8; first_valid_s=219.0308; last_valid_s=233.73198 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7017114914425427; gap_median_mm=5.187; max_contact_run_s=0.6421999999997183 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.38545; acc_range=[-50.4992, -36.9314] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-44.89405083060819; acc_real_mm_s2=-11492.877012635696; ratio_to_g=1.1715470960892655; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.782235154437801; ratio=0.9238896971523626 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.217569545921356; ratio=0.8535721725042843 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.78; freq_video_hz=0.5617977528089888; freq_real_hz=8.98876404494382; period_track_s=1.723799999999244 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.03157303370828994 | расхождение <= 10 % |
| e ударов | OK | n_impacts=8; n_e_valid=4; e_median=0.46215; e_min=0.1228; e_max=1.2579 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.6196600000000103; min_s=0.8129600000000039; max_s=2.1034099999999967; rate_video_hz=0.6174135312349466 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=2; impact_count=8 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: OK**
