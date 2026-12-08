| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=3163; measurement_impact_rows=48; impacts_csv=48; summary_n_frames=3163; analysis_n_frames=3163 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=17.0; max_jump_px=50.565999999999974; p95_over_r=1.4166666666666667; max_over_r=4.213833333333331 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=1.0; n_valid=3163; n_absent=0; n_interp=135; first_valid_s=0.0; last_valid_s=109.97231 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.6117609864053114; gap_median_mm=4.484; max_contact_run_s=2.6780599999998316 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=17; rms_median_mm=0.9171; acc_range=[-111.3719, -4.4208] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-60.433434987620586; acc_real_mm_s2=-9747.308729153323; ratio_to_g=0.9936094525130809; k=12.7 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=12.7; k_traj=12.740775514348586; ratio=1.0032106704211485 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=2.4; ball_r_px=12.0; s_required_by_g=2.384662686031394; ratio=1.0064316492468504 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.66944; freq_video_hz=0.5990032585777266; freq_real_hz=7.607341383937127; period_track_s=1.669439999999895 | реально 5.0..15.0 Гц при k=12.7 |
| период: калибровка vs трек | OK | rel_diff=6.2911574018557e-14 | расхождение <= 10 % |
| e ударов | OK | n_impacts=48; n_e_valid=11; e_median=0.2659; e_min=-0.0364; e_max=0.9798 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.6369699999999998; min_s=0.32727999999999824; max_s=21.0501; rate_video_hz=0.6108847443752787 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=6; impact_count=48 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
