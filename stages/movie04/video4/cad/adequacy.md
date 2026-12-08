| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=4061; measurement_impact_rows=67; impacts_csv=67; summary_n_frames=4061; analysis_n_frames=4061 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=8.891000000000028; max_jump_px=40.18799999999999; p95_over_r=0.740916666666669; max_over_r=3.348999999999999 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9896577197734548; n_valid=4019; n_absent=42; n_interp=177; first_valid_s=120.00662; last_valid_s=259.97412 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6516546404578253; gap_median_mm=5.605; max_contact_run_s=1.1030399999999645 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=57; rms_median_mm=0.7933; acc_range=[-127.8134, -16.8189] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-65.11773672736923; acc_real_mm_s2=-10502.839756757383; ratio_to_g=1.0706258671516191; k=12.7 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=12.7; k_traj=12.27396427627052; ratio=0.9664538800213008 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.4; ball_r_px=12.0; s_required_by_g=2.569502081163886; ratio=0.9340331022082271 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.758; freq_video_hz=0.5688282138794084; freq_real_hz=7.224118316268487; period_track_s=1.7579699999999434 | реально 5.0..15.0 Гц при k=12.7 |
| период: калибровка vs трек | OK | rel_diff=1.7064846448575576e-05 | расхождение <= 10 % |
| e ударов | OK | n_impacts=67; n_e_valid=24; e_median=0.8473999999999999; e_min=0.1035; e_max=1.2567 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.6316400000000044; min_s=0.3285099999999943; max_s=14.93526; rate_video_hz=0.6128802922213217 | информационно |
| серии через 1T | OK | selected_series=3; near_miss=0; valid_intervals=15; impact_count=67 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: OK**
