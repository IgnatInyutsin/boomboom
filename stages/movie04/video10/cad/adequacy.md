| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=7972; measurement_impact_rows=83; impacts_csv=83; summary_n_frames=7972; analysis_n_frames=7972 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=6.0; max_jump_px=23.0; p95_over_r=0.3076923076923077; max_over_r=1.1794871794871795 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.995609633718013; n_valid=7937; n_absent=35; n_interp=1; first_valid_s=20.01845; last_valid_s=285.96354 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6855234975431523; gap_median_mm=5.15; max_contact_run_s=1.6680000000008022 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=71; rms_median_mm=0.2719; acc_range=[-129.6584, -0.7151] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-41.8474833093181; acc_real_mm_s2=-10712.955727185434; ratio_to_g=1.0920444166346008; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=15.310868668656436; ratio=0.9569292917910273 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.9; ball_r_px=19.5; s_required_by_g=4.258973224874943; ratio=0.9157136694876771 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.81; freq_video_hz=0.5524861878453039; freq_real_hz=8.839779005524862; period_track_s=1.9682400000009466 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.08742541436516382 | расхождение <= 10 % |
| e ударов | OK | n_impacts=83; n_e_valid=51; e_median=0.8683; e_min=0.164; e_max=1.2871 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.194589999999998; min_s=0.41856999999998834; max_s=14.126219999999996; rate_video_hz=0.45566597861103936 | информационно |
| серии через 1T | OK | selected_series=5; near_miss=0; valid_intervals=24; impact_count=83 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: OK**
