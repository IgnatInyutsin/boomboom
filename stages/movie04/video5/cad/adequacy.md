| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=3163; measurement_impact_rows=35; impacts_csv=35; summary_n_frames=3163; analysis_n_frames=3163 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=15.011899999999992; max_jump_px=66.0; p95_over_r=0.7698410256410252; max_over_r=3.3846153846153846 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9962061334176415; n_valid=3151; n_absent=0; n_interp=62; first_valid_s=0.0; last_valid_s=109.97231 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | WARN | frac_above_2mm=0.6420184068549667; gap_median_mm=4.604; max_contact_run_s=2.6780599999998316 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=34; rms_median_mm=0.43095; acc_range=[-75.8639, -2.0855] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-46.50369412350888; acc_real_mm_s2=-11904.945695618273; ratio_to_g=1.2135520586766844; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=14.52415172213522; ratio=0.9077594826334513 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.732853028839069; ratio=0.8240272783109512 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.66944; freq_video_hz=0.5990032585777266; freq_real_hz=9.584052137243626; period_track_s=1.669439999999895 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=6.2911574018557e-14 | расхождение <= 10 % |
| e ударов | OK | n_impacts=35; n_e_valid=14; e_median=0.5455000000000001; e_min=-0.0043; e_max=1.0598 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.0431300000000006; min_s=0.4177800000000005; max_s=13.482039999999998; rate_video_hz=0.48944511607190916 | информационно |
| серии через 1T | OK | selected_series=1; near_miss=0; valid_intervals=7; impact_count=35 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
