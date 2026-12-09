| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=450; measurement_impact_rows=7; impacts_csv=7; summary_n_frames=450; analysis_n_frames=450 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=10.654399999999974; max_jump_px=49.67700000000002; p95_over_r=0.6658999999999984; max_over_r=3.1048125000000013 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9533333333333334; n_valid=429; n_absent=21; n_interp=43; first_valid_s=125.01521; last_valid_s=139.99569 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.8158508158508159; gap_median_mm=11.697; max_contact_run_s=0.43368000000020857 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.48095; acc_range=[-54.2151, -49.3689] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-51.390773137705565; acc_real_mm_s2=-13156.037923252625; ratio_to_g=1.341084395846343; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=13.816305512877165; ratio=0.8635190945548228 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=4.291470066708298; ratio=0.745665226660781 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.81; freq_video_hz=0.5524861878453039; freq_real_hz=8.839779005524862; period_track_s=1.9348800000009305 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.06899447513863562 | расхождение <= 10 % |
| e ударов | OK | n_impacts=7; n_e_valid=5; e_median=0.7421; e_min=0.2959; e_max=1.144 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.9967199999999963; min_s=1.4044600000000003; max_s=4.588070000000002; rate_video_hz=0.5008213470090959 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=2; impact_count=7 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
