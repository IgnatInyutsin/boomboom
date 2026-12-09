| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=19120; measurement_impact_rows=93; impacts_csv=93; summary_n_frames=19120; analysis_n_frames=19120 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=28.0; p95_over_r=0.3125; max_over_r=1.75 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.7185669456066945; n_valid=13739; n_absent=5300; n_interp=593; first_valid_s=20.01581; last_valid_s=680.95229 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7879758352136255; gap_median_mm=7.447; max_contact_run_s=0.6914000000000442 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=284; rms_median_mm=0.2531; acc_range=[-94.3604, -6.0846] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-39.83791957956686; acc_real_mm_s2=-10198.507412369116; ratio_to_g=1.0396032020763624; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.69228468606382; ratio=0.9807677928789887 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.3267302466443596; ratio=0.9619054635487229 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.664; freq_video_hz=0.6009615384615384; freq_real_hz=9.615384615384615; period_track_s=1.5902200000001017 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.04433894230763117 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=93; n_e_valid=33; e_median=0.9409; e_min=0.1393; e_max=1.2699 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=3.3593550000000008; min_s=0.29732000000001335; max_s=42.289519999999925; rate_video_hz=0.2976761908163918 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=13; impact_count=93 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
