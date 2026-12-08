| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=431; measurement_impact_rows=11; impacts_csv=11; summary_n_frames=431; analysis_n_frames=431 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=15.549999999999955; max_jump_px=42.0; p95_over_r=1.2958333333333296; max_over_r=3.5 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=431; n_absent=0; n_interp=5; first_valid_s=60.02916; last_valid_s=74.98428 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5823665893271461; gap_median_mm=4.645; max_contact_run_s=0.9042799999999431 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=5; rms_median_mm=0.8697; acc_range=[-110.8308, -47.0152] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-55.76687579298452; acc_real_mm_s2=-8994.639396650473; ratio_to_g=0.916884749913402; k=12.7 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=12.7; k_traj=13.263139767515018; ratio=1.0443417139775606 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.4; ball_r_px=12.0; s_required_by_g=2.2005233997921647; ratio=1.0906496155535885 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.66944; freq_video_hz=0.5990032585777266; freq_real_hz=7.607341383937127; period_track_s=1.669439999999895 | реально 5.0..15.0 Гц при k=12.7 |
| период: калибровка vs трек | OK | rel_diff=6.2911574018557e-14 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=11; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.3552949999999981; min_s=0.4361200000000025; max_s=3.3614200000000096; rate_video_hz=0.7378467418532507 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=2; impact_count=11 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
