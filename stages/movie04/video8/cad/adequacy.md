| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=13490; measurement_impact_rows=229; impacts_csv=229; summary_n_frames=13490; analysis_n_frames=13490 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | FAIL | p95_jump_px=21.0; max_jump_px=121.0; p95_over_r=2.1; max_over_r=12.1 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9959229058561898; n_valid=13435; n_absent=46; n_interp=1646; first_valid_s=20.0155; last_valid_s=479.96293 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.6814291030889468; gap_median_mm=6.524; max_contact_run_s=2.6938999999996156 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=26; rms_median_mm=0.96855; acc_range=[-119.8259, -1.2143] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | FAIL | acc_video_mm_s2=-74.18800587983363; acc_real_mm_s2=-18992.129505237408; ratio_to_g=1.9359968914615096; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=11.499200723371175; ratio=0.7187000452106984 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | FAIL | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=3.871993782923019; ratio=0.51652975498586 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.9997; freq_video_hz=0.5000750112516877; freq_real_hz=8.001200180027004; period_track_s=2.080099999999703 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.040206030904487246 | расхождение <= 10 % |
| e ударов | OK | n_impacts=229; n_e_valid=37; e_median=0.3581; e_min=-0.0311; e_max=1.1883 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.4133899999999926; min_s=0.2531500000000051; max_s=11.120380000000011; rate_video_hz=0.7075188023121751 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=16; impact_count=229 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: FAIL**
