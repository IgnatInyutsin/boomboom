| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=442; measurement_impact_rows=8; impacts_csv=8; summary_n_frames=442; analysis_n_frames=442 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=38.0; p95_over_r=0.3333333333333333; max_over_r=2.111111111111111 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=442; n_absent=0; n_interp=2; first_valid_s=505.0005; last_valid_s=519.9985 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6538461538461539; gap_median_mm=6.0595; max_contact_run_s=0.9862899999990304 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=8; rms_median_mm=0.37825; acc_range=[-64.4821, -41.7096] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-49.236841893251224; acc_real_mm_s2=-12604.631524672313; ratio_to_g=1.2848757925252103; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.115277128914954; ratio=0.8822048205571846 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=4.625552853090757; ratio=0.7782853454143344 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=2.03; freq_video_hz=0.4926108374384237; freq_real_hz=7.881773399014779; period_track_s=0.37410999999963224 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.8157093596060925 | расхождение <= 10 % |
| e ударов | OK | n_impacts=8; n_e_valid=3; e_median=0.4382; e_min=0.2244; e_max=0.848 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.9154999999999518; min_s=0.35327999999998383; max_s=5.658800000000042; rate_video_hz=0.5220569042025712 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=8 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
