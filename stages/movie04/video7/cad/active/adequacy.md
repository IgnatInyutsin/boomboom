| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=441; measurement_impact_rows=3; impacts_csv=3; summary_n_frames=441; analysis_n_frames=441 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=20.0; p95_over_r=0.2777777777777778; max_over_r=1.1111111111111112 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=441; n_absent=0; n_interp=1; first_valid_s=505.0005; last_valid_s=519.96449 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.4897959183673469; gap_median_mm=1.88; max_contact_run_s=1.7685199999982615 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=5; rms_median_mm=0.2055; acc_range=[-54.621, -45.0347] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-50.14959006722727; acc_real_mm_s2=-12838.295057210182; ratio_to_g=1.3086947051182651; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=13.986234643374049; ratio=0.874139665210878 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.7113009384257545; ratio=0.764120154294986 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=2.03; freq_video_hz=0.4926108374384237; freq_real_hz=7.881773399014779; period_track_s=1.9385699999980943 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.04503940886793374 | расхождение <= 10 % |
| e ударов | OK | n_impacts=3; n_e_valid=1; e_median=0.6702; e_min=0.6702; e_max=0.6702 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=4.9730849999999975; min_s=2.636480000000006; max_s=7.309689999999989; rate_video_hz=0.20108242670294205 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=3 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
