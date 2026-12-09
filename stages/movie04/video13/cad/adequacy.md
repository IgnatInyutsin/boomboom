| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=19120; measurement_impact_rows=278; impacts_csv=278; summary_n_frames=19120; analysis_n_frames=19120 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | WARN | p95_jump_px=15.353400000000011; max_jump_px=67.0; p95_over_r=0.9595875000000007; max_over_r=4.1875 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9989016736401674; n_valid=19099; n_absent=21; n_interp=2981; first_valid_s=20.01581; last_valid_s=680.95229 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.8408817215561024; gap_median_mm=19.088; max_contact_run_s=0.9679600000000619 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=251; rms_median_mm=0.1818; acc_range=[-88.9054, -0.0] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | OK | acc_video_mm_s2=-37.65539006798379; acc_real_mm_s2=-9639.77985740385; ratio_to_g=0.9826483035070184; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | OK | k=16.0; k_traj=16.14064658442108; ratio=1.0087904115263175 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | OK | s_px_per_mm=3.2; ball_r_px=16.0; s_required_by_g=3.144474571222459; ratio=1.017658094387437 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.664; freq_video_hz=0.6009615384615384; freq_real_hz=9.615384615384615; period_track_s=1.5902200000001017 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | OK | rel_diff=0.04433894230763117 | расхождение <= 10 % |
| e ударов | WARN | n_impacts=278; n_e_valid=78; e_median=0.048350000000000004; e_min=-0.0475; e_max=1.2344 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.6596400000000102; min_s=0.2685100000001057; max_s=19.642660000000035; rate_video_hz=0.6025403099467317 | информационно |
| серии через 1T | OK | selected_series=5; near_miss=1; valid_intervals=47; impact_count=278 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png']; expected=['track_start.png', 'track_mid.png', 'track_end.png', 'track_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
