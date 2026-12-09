| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=435; measurement_impact_rows=6; impacts_csv=6; summary_n_frames=435; analysis_n_frames=435 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=9.0; p95_over_r=0.25; max_over_r=0.45 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9195402298850575; n_valid=400; n_absent=35; n_interp=22; first_valid_s=120.00662; last_valid_s=134.96866 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6475; gap_median_mm=4.363; max_contact_run_s=0.5859900000002227 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=7; rms_median_mm=0.2684; acc_range=[-43.1028, -11.3422] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-37.29879835958435; acc_real_mm_s2=-9548.492380053594; ratio_to_g=0.9733427502603053; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=16.21761862965569; ratio=1.0136011643534806 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=4.0; ball_r_px=20.0; s_required_by_g=3.893371001041221; ratio=1.0273873203787316 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.758; freq_video_hz=0.5688282138794084; freq_real_hz=9.101251422070535; period_track_s=1.689030000000642 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.03923208191089764 | расхождение <= 10 % |
| e ударов | OK | n_impacts=6; n_e_valid=4; e_median=0.8751; e_min=0.1238; e_max=1.2862 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.8824299999999994; min_s=0.5222499999999997; max_s=2.8968699999999927; rate_video_hz=0.5312282528433994 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=1; impact_count=6 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
