| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=15158; measurement_impact_rows=89; impacts_csv=89; summary_n_frames=15158; analysis_n_frames=15158 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=22.0; p95_over_r=0.29411764705882354; max_over_r=1.2941176470588236 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.7758279456392664; n_valid=11760; n_absent=3397; n_interp=209; first_valid_s=20.02803; last_valid_s=525.56876 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6616496598639455; gap_median_mm=4.2995; max_contact_run_s=1.2350599999999083 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=193; rms_median_mm=0.2289; acc_range=[-95.3049, -1.7382] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-39.595606239949205; acc_real_mm_s2=-10136.475197426997; ratio_to_g=1.0332798366388376; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.740227507705677; ratio=0.9837642192316048 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.4; ball_r_px=17.0; s_required_by_g=3.5131514445720478; ratio=0.967792039040369 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.5; freq_video_hz=0.6666666666666666; freq_real_hz=10.666666666666666; period_track_s=1.9026599999998588 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.26843999999990587 | расхождение <= 10 % |
| e ударов | OK | n_impacts=89; n_e_valid=41; e_median=0.3393; e_min=-0.0349; e_max=1.2431 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.2740950000000026; min_s=0.4318099999999987; max_s=46.42740999999995; rate_video_hz=0.43973536725598483 | информационно |
| серии через 1T | OK | selected_series=4; near_miss=0; valid_intervals=19; impact_count=89 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
