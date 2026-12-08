| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=450; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=450; analysis_n_frames=450 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=3.2680000000000007; max_jump_px=6.4220000000000255; p95_over_r=0.3268000000000001; max_over_r=0.6422000000000025 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9066666666666666; n_valid=408; n_absent=42; n_interp=105; first_valid_s=120.00046; last_valid_s=134.66718 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| параболичность полёта | OK | n_flights=7; rms_median_mm=0.3249; acc_range=[-78.6887, -42.8369] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-53.20887161407806; acc_real_mm_s2=-13621.471133203984; ratio_to_g=1.3885291675029545; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=13.578208686587914; ratio=0.8486380429117446 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=2.0; ball_r_px=10.0; s_required_by_g=2.777058335005909; ratio=0.7201865278770762 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.7456; freq_video_hz=0.5729; freq_real_hz=9.1664; period_track_s=1.5665100000003065 | реально 5.0..15.0 Гц при k=16 |
| период: калибровка vs трек | WARN | rel_diff=0.10259509624180428 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=3; e_median=0.3148; e_min=0.2496; e_max=0.5515 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=1.7872449999999986; min_s=1.684430000000006; max_s=6.054009999999991; rate_video_hz=0.5595203791310093 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png']; expected=['track_active_start.png', 'track_active_mid.png', 'track_active_end.png', 'track_active_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
