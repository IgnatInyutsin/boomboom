| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=4061; measurement_impact_rows=54; impacts_csv=54; summary_n_frames=4061; analysis_n_frames=4061 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=36.0; p95_over_r=0.3; max_over_r=1.8 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9000246244767298; n_valid=3655; n_absent=401; n_interp=94; first_valid_s=120.00662; last_valid_s=259.97412 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6856361149110807; gap_median_mm=5.632; max_contact_run_s=0.8617499999999723 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=67; rms_median_mm=0.2347; acc_range=[-62.7466, -9.8786] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-39.516750885276814; acc_real_mm_s2=-10116.288226630864; ratio_to_g=1.0312220414506488; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.755924428761366; ratio=0.9847452767975854 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=4.0; ball_r_px=20.0; s_required_by_g=4.124888165802595; ratio=0.9697232601751531 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.758; freq_video_hz=0.5688282138794084; freq_real_hz=9.101251422070535; period_track_s=1.7579699999999434 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=1.7064846448575576e-05 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=54; n_e_valid=24; e_median=0.9051; e_min=0.1238; e_max=1.2119 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.016280000000023; min_s=0.33203000000000316; max_s=7.371110000000016; rate_video_hz=0.4959628623008652 | информационно |
| серии через 1T | OK | selected_series=3; near_miss=0; valid_intervals=13; impact_count=54 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
