| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=438; measurement_impact_rows=0; impacts_csv=0; summary_n_frames=438; analysis_n_frames=438 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=2.0; max_jump_px=3.0; p95_over_r=0.18181818181818182; max_over_r=0.2727272727272727 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | WARN | valid_frac=0.0639269406392694; n_valid=28; n_absent=409; n_interp=0; first_valid_s=13.46285; last_valid_s=14.38778 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=1; rms_median_mm=0.2307; acc_range=[-24.6224, -24.6224] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-24.622423251311467; acc_real_mm_s2=-6303.340352335736; ratio_to_g=0.6425423396876387; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=19.960393902015387; ratio=1.2475246188759617 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=2.2; ball_r_px=11.0; s_required_by_g=1.4135931473128054; ratio=1.5563176747016134 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.763; freq_video_hz=0.567; freq_real_hz=9.072; period_track_s=0.3768599999999971 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | WARN | rel_diff=0.7862393647192303 | расхождение <= 10 % |
| e ударов | N/A | n_impacts=0; n_e_valid=0; e_median=— | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | N/A |  | ударов меньше двух |
| серии через 1T | N/A | impact_count=0 | нужно >= 3 ударов |
| замершие кадры | OK | freeze_pairs=0 | 0 — OK; повторы учитываются как замирания |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
