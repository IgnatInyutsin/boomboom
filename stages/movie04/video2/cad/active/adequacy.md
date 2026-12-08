| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=438; measurement_impact_rows=7; impacts_csv=7; summary_n_frames=438; analysis_n_frames=438 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.505599999999951; max_jump_px=17.458999999999946; p95_over_r=0.5005090909090865; max_over_r=1.5871818181818134 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=438; n_absent=0; n_interp=81; first_valid_s=120.00094; last_valid_s=134.97108 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=2; rms_median_mm=0.34904999999999997; acc_range=[-38.6838, -36.8472] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-37.765474918460335; acc_real_mm_s2=-9667.961579125846; ratio_to_g=0.985521058014867; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=16.1171047460722; ratio=1.0073190466295125 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.2; ball_r_px=11.0; s_required_by_g=2.1681463276327078; ratio=1.01469166170259 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.763; freq_video_hz=0.567; freq_real_hz=9.072; period_track_s=1.8842999999993992 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | OK | rel_diff=0.06880317640351635 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=7; n_e_valid=3; e_median=0.1766; e_min=0.1585; e_max=0.9318 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.876694999999998; min_s=0.3735100000000102; max_s=3.7819800000000043; rate_video_hz=0.5328516354548827 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=2; impact_count=7 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
