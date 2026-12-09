| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=8847; measurement_impact_rows=105; impacts_csv=105; summary_n_frames=8847; analysis_n_frames=8847 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=29.0; p95_over_r=0.2777777777777778; max_over_r=1.6111111111111112 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9230247541539505; n_valid=8166; n_absent=681; n_interp=144; first_valid_s=20.10852; last_valid_s=318.96508 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7176096007837375; gap_median_mm=5.258; max_contact_run_s=1.3857999999993922 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=118; rms_median_mm=0.34525; acc_range=[-114.5437, -11.829] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-40.99318627532987; acc_real_mm_s2=-10494.255686484446; ratio_to_g=1.069750834504021; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.469585091675388; ratio=0.9668490682297117 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.6; ball_r_px=18.0; s_required_by_g=3.8511030042144756; ratio=0.9347971207366618 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.78; freq_video_hz=0.5617977528089888; freq_real_hz=8.98876404494382; period_track_s=1.7575999999992291 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.012584269663354446 | расхождение <= 10 % |
| e ударов | OK | n_impacts=105; n_e_valid=49; e_median=0.5573; e_min=-0.0456; e_max=1.2251 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.0354600000000005; min_s=0.2883000000000209; max_s=11.99248; rate_video_hz=0.49128943825965615 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=1; valid_intervals=19; impact_count=105 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
