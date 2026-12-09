| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=5.0; max_jump_px=20.0; p95_over_r=0.3125; max_over_r=1.25 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.8930957683741648; n_valid=401; n_absent=48; n_interp=9; first_valid_s=20.02006; last_valid_s=34.96837 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.7531172069825436; gap_median_mm=8.177; max_contact_run_s=0.6006599999999622 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=8; rms_median_mm=0.16375; acc_range=[-53.935, -38.1739] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-43.727684974895155; acc_real_mm_s2=-11194.28735357316; ratio_to_g=1.141109821974838; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.97808396646752; ratio=0.93613024790422 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.6515514303194814; ratio=0.8763398410412162 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.434; freq_video_hz=0.697350069735007; freq_real_hz=11.157601115760112; period_track_s=1.4682799999999077 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.023905160390451687 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=1; e_median=0.6285; e_min=0.6285; e_max=0.6285 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.315129999999998; min_s=1.3751200000000026; max_s=5.638349999999999; rate_video_hz=0.43194118688799366 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=1; valid_intervals=2; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
