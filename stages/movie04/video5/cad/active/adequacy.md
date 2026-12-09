| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=431; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=431; analysis_n_frames=431 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=34.31099999999998; p95_over_r=0.3076923076923077; max_over_r=1.7595384615384604 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9837587006960556; n_valid=424; n_absent=0; n_interp=3; first_valid_s=60.06394; last_valid_s=74.98428 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5754716981132075; gap_median_mm=3.3099999999999996; max_contact_run_s=0.8347199999999475 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=7; rms_median_mm=0.3424; acc_range=[-82.312, -34.7137] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-44.07252714496205; acc_real_mm_s2=-11282.566949110285; ratio_to_g=1.1501087613771952; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.919371447922511; ratio=0.932460715495157 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.485424169371061; ratio=0.8694829859417401 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.66944; freq_video_hz=0.5990032585777266; freq_real_hz=9.584052137243626; period_track_s=1.669439999999895 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=6.2911574018557e-14 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=2; e_median=0.5016; e_min=0.1501; e_max=0.8531 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.845450000000003; min_s=2.4099899999999934; max_s=6.30545; rate_video_hz=0.35143826108348375 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
