| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=968; measurement_impact_rows=9; impacts_csv=9; summary_n_frames=968; analysis_n_frames=968 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=36.0; p95_over_r=0.4166666666666667; max_over_r=3.0 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9762396694214877; n_valid=945; n_absent=23; n_interp=5; first_valid_s=0.0; last_valid_s=34.99408 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | FAIL | frac_above_2mm=0.3396825396825397; gap_median_mm=0.801; max_contact_run_s=6.079919999999916 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | N/A | n_flights=0; rms_median_mm=—; acc_range=[None, None] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | N/A | acc_video_mm_s2=—; acc_real_mm_s2=—; ratio_to_g=—; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | N/A | k=16.0; ratio=— | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | N/A | s_px_per_mm=2.4; ball_r_px=12.0; ratio=— | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7; freq_video_hz=0.5882352941176471; freq_real_hz=9.411764705882353; period_track_s=0.3980899999999945 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.7658294117647091 | расхождение <= 10 % |
| e ударов | OK | n_impacts=9; n_e_valid=2; e_median=0.26965; e_min=0.0461; e_max=0.4932 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.0849399999999996; min_s=0.27250000000000085; max_s=4.3516200000000005; rate_video_hz=0.479630109259739 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=9 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
