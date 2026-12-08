| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=6457; measurement_impact_rows=27; impacts_csv=27; summary_n_frames=6457; analysis_n_frames=6457 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=4.0; max_jump_px=42.12099999999998; p95_over_r=0.4; max_over_r=4.212099999999998 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=6457; n_absent=0; n_interp=38; first_valid_s=19.99962; last_valid_s=239.9614 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=26; rms_median_mm=0.7316; acc_range=[-85.6942, -0.015] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-45.86784752182253; acc_real_mm_s2=-11742.168965586568; ratio_to_g=1.196959119835532; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.62447632055886; ratio=0.9140297700349288 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=2.393918239671064; ratio=0.8354504205101048 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7125; freq_video_hz=0.5839; freq_real_hz=9.3424; period_track_s=1.7034999999999911 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | OK | rel_diff=0.005255474452559871 | расхождение <= 10 % |
| e ударов | OK | n_impacts=27; n_e_valid=14; e_median=0.5185; e_min=-0.048; e_max=1.0018 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=3.0033050000000046; min_s=0.4410699999999963; max_s=40.50536000000001; rate_video_hz=0.3329665152223962 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=27 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
