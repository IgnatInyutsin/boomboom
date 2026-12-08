| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=440; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=440; analysis_n_frames=440 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.683900000000008; max_jump_px=24.076999999999998; p95_over_r=0.5683900000000008; max_over_r=2.4076999999999997 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=440; n_absent=0; n_interp=1; first_valid_s=120.03181; last_valid_s=134.98894 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=4; rms_median_mm=0.85995; acc_range=[-64.5335, -43.8296] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-49.57708279478433; acc_real_mm_s2=-12691.733195464789; ratio_to_g=1.293754658049418; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.066758109314781; ratio=0.8791723818321738 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=2.587509316098836; ratio=0.7729440769764577 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7125; freq_video_hz=0.5839416058394161; freq_real_hz=9.343065693430658; period_track_s=1.6353599999999915 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | OK | rel_diff=0.04504525547445748 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=3; e_median=0.4653; e_min=0.1349; e_max=0.8041 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.9920650000000037; min_s=1.5122499999999945; max_s=8.041780000000003; rate_video_hz=0.5019916518788283 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
