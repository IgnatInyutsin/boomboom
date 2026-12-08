| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=10471; measurement_impact_rows=101; impacts_csv=101; summary_n_frames=10471; analysis_n_frames=10471 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=4.123150000000043; max_jump_px=41.66399999999999; p95_over_r=0.4123150000000043; max_over_r=4.1663999999999985 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.8664883965237322; n_valid=9073; n_absent=1395; n_interp=2555; first_valid_s=3.96668; last_valid_s=349.00133 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=109; rms_median_mm=0.3978; acc_range=[-117.6825, -0.1138] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-49.92983523994411; acc_real_mm_s2=-12782.037821425693; ratio_to_g=1.3029600225714264; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.01697946869391; ratio=0.8760612167933693 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=2.605920045142853; ratio=0.7674832555694789 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7456; freq_video_hz=0.5729; freq_real_hz=9.1664; period_track_s=1.6998300000003326 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | OK | rel_diff=0.026220210815574855 | расхождение <= 10 % |
| e ударов | OK | n_impacts=101; n_e_valid=21; e_median=0.5517; e_min=-0.0016; e_max=1.2408 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.0017500000000084; min_s=0.2602899999999977; max_s=19.823459999999997; rate_video_hz=0.4995628824778298 | информационно |
| серии через 1T | OK | selected_series=2; near_miss=0; valid_intervals=15; impact_count=101 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
