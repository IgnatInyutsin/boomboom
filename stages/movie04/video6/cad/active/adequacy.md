| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=415; measurement_impact_rows=9; impacts_csv=9; summary_n_frames=415; analysis_n_frames=415 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=16.0; max_jump_px=20.0; p95_over_r=1.3333333333333333; max_over_r=1.6666666666666667 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=415; n_absent=0; n_interp=0; first_valid_s=60.00019; last_valid_s=74.98214 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.3614457831325301; gap_median_mm=1.466; max_contact_run_s=0.6876099999999568 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | N/A | n_flights=0; rms_median_mm=—; acc_range=[None, None] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | N/A | acc_video_mm_s2=—; acc_real_mm_s2=—; ratio_to_g=—; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | N/A | k=16.0; ratio=— | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | N/A | s_px_per_mm=2.4; ball_r_px=12.0; ratio=— | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7; freq_video_hz=0.5882352941176471; freq_real_hz=9.411764705882353; period_track_s=1.700929999999893 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.0005470588234665129 | расхождение <= 10 % |
| e ударов | OK | n_impacts=9; n_e_valid=5; e_median=0.214; e_min=-0.0319; e_max=1.1383 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.1276900000000012; min_s=0.3950499999999977; max_s=4.3471700000000055; rate_video_hz=0.8867685268114455 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=9 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
