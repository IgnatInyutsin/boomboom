| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=6456; measurement_impact_rows=89; impacts_csv=89; summary_n_frames=6456; analysis_n_frames=6456 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=6.0; max_jump_px=39.09000000000003; p95_over_r=0.6; max_over_r=3.9090000000000034 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=6456; n_absent=0; n_interp=265; first_valid_s=20.03369; last_valid_s=239.9614 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=71; rms_median_mm=0.6095; acc_range=[-94.2567, -0.0] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-44.769746061760536; acc_real_mm_s2=-11461.054991810697; ratio_to_g=1.1683032611427826; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.802742626343294; ratio=0.9251714141464559 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=2.336606522285565; ratio=0.855942145553753 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7125; freq_video_hz=0.5839416058394161; freq_real_hz=9.343065693430658; period_track_s=1.7716399999999908 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | OK | rel_diff=0.03453430656933774 | расхождение <= 10 % |
| e ударов | OK | n_impacts=89; n_e_valid=40; e_median=0.6698; e_min=-0.0417; e_max=1.2244 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8730800000000016; min_s=0.31738999999999606; max_s=11.371690000000001; rate_video_hz=0.5338800264804489 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=11; impact_count=89 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
