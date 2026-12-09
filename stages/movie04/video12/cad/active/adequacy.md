| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=443; measurement_impact_rows=8; impacts_csv=8; summary_n_frames=443; analysis_n_frames=443 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=14.554649999999953; max_jump_px=41.90100000000001; p95_over_r=0.909665624999997; max_over_r=2.6188125000000007 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=443; n_absent=0; n_interp=105; first_valid_s=219.0308; last_valid_s=233.96855 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.5620767494356659; gap_median_mm=2.429; max_contact_run_s=1.1829999999994811 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=3; rms_median_mm=0.3711; acc_range=[-51.9515, -50.3033] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-51.6969347380152; acc_real_mm_s2=-13234.415292931892; ratio_to_g=1.3490739340399482; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=13.775333029285541; ratio=0.8609583143303463 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=4.317036588927834; ratio=0.7412492190145514 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.78; freq_video_hz=0.5617977528089888; freq_real_hz=8.98876404494382; period_track_s=1.723799999999244 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.03157303370828994 | расхождение <= 10 % |
| e ударов | OK | n_impacts=8; n_e_valid=2; e_median=0.5133; e_min=0.0867; e_max=0.9399 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.6835800000000063; min_s=0.3251300000000015; max_s=3.6912399999999934; rate_video_hz=0.5939723684054196 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=8 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
