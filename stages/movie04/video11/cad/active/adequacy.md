| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=4.0; max_jump_px=18.0; p95_over_r=0.23529411764705882; max_over_r=1.0588235294117647 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9420935412026726; n_valid=423; n_absent=26; n_interp=5; first_valid_s=60.15084; last_valid_s=74.97157 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6217494089834515; gap_median_mm=2.811; max_contact_run_s=0.6342200000000204 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.39405; acc_range=[-92.9361, -28.9437] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-45.44319837542024; acc_real_mm_s2=-11633.45878410758; ratio_to_g=1.1858775518967972; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.69264747546879; ratio=0.9182904672167994 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.4; ball_r_px=17.0; s_required_by_g=4.03198367644911; ratio=0.8432573821812478 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.5; freq_video_hz=0.6666666666666666; freq_real_hz=10.666666666666666; period_track_s=1.9694200000000635 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.31294666666670895 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=3; e_median=0.8585; e_min=0.2333; e_max=0.9897 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.1532850000000003; min_s=0.4318099999999987; max_s=9.24861; rate_video_hz=0.4644067088193155 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
