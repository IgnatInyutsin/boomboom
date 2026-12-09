| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=4422; measurement_impact_rows=44; impacts_csv=44; summary_n_frames=4422; analysis_n_frames=4422 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=11.0; max_jump_px=72.0; p95_over_r=0.9166666666666666; max_over_r=6.0 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9947987336047037; n_valid=4399; n_absent=23; n_interp=10; first_valid_s=0.0; last_valid_s=159.98844 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | FAIL | frac_above_2mm=0.2191407137985906; gap_median_mm=0.728; max_contact_run_s=6.079919999999991 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | N/A | n_flights=0; rms_median_mm=—; acc_range=[None, None] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | N/A | acc_video_mm_s2=—; acc_real_mm_s2=—; ratio_to_g=—; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | N/A | k=16.0; ratio=— | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | N/A | s_px_per_mm=2.4; ball_r_px=12.0; ratio=— | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7; freq_video_hz=0.5882352941176471; freq_real_hz=9.411764705882353; period_track_s=1.7371199999999973 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.021835294117645516 | расхождение <= 10 % |
| e ударов | OK | n_impacts=44; n_e_valid=17; e_median=0.3714; e_min=-0.0212; e_max=0.9157 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.9232099999999974; min_s=0.3265999999999991; max_s=7.4909099999999995; rate_video_hz=0.5199640184899212 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=8; impact_count=44 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
