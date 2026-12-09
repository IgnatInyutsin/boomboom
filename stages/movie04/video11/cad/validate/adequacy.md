| Проверка | Статус | Значение | Критерий |
|---|---|---|---|
| целостность строк | OK | frame_rows=449; measurement_impact_rows=5; impacts_csv=5; summary_n_frames=449; analysis_n_frames=449 | число кадров и ударов совпадает во всех файлах |
| удары: порядок и зазор | OK | sorted=True; max_abs_gap_mm=0.0 | времена возрастают, gap=0 в строках impact |
| непрерывность трека | OK | p95_jump_px=4.0; max_jump_px=19.0; p95_over_r=0.23529411764705882; max_over_r=1.1176470588235294 | p95 <= 1.5r, max <= 3.5r |
| покрытие шарика | OK | valid_frac=0.9643652561247216; n_valid=433; n_absent=16; n_interp=0; first_valid_s=20.02803; last_valid_s=34.98228 | valid_frac >= 0.3; ниже 0.05 — FAIL |
| шарик выше платформы | OK | frac_above_2mm=0.6420323325635104; gap_median_mm=3.189; max_contact_run_s=1.0014000000000323 | доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с |
| параболичность полёта | OK | n_flights=6; rms_median_mm=0.5765; acc_range=[-64.1361, -5.4834] | RMS медиана <= 1.5 мм (WARN до 2.5) |
| ускорение полёта vs g | WARN | acc_video_mm_s2=-27.247027061316157; acc_real_mm_s2=-6975.238927696936; ratio_to_g=0.7110335298365889; k=16.0 | |a_real|/g в [0.75, 1.3]; WARN до [0.6, 1.6] |
| k_traj vs k | WARN | k=16.0; k_traj=18.97470104654093; ratio=1.185918815408808 | |k_traj/k-1| <= 0.15; WARN до 0.25 |
| масштаб: шарик vs g | WARN | s_px_per_mm=3.4; ball_r_px=17.0; s_required_by_g=2.417514001444402; ratio=1.4064034367406304 | g/|a_real| в [0.75, 1.3]; вне — масштаб по видимому шарику сомнителен |
| частота стола | OK | period_video_s=1.5; freq_video_hz=0.6666666666666666; freq_real_hz=10.666666666666666; period_track_s=2.16970000000007 | реально 5.0..15.0 Гц при k=16.0 |
| период: калибровка vs трек | WARN | rel_diff=0.44646666666671325 | расхождение <= 10 % |
| e ударов | OK | n_impacts=5; n_e_valid=2; e_median=0.25070000000000003; e_min=0.2047; e_max=0.2967 | медиана e в [0.2, 0.9]; e — при надёжных скоростях до/после |
| интервалы ударов | OK | median_s=2.304459999999999; min_s=0.6040800000000033; max_s=3.6831400000000016; rate_video_hz=0.43394114022374025 | информационно |
| серии через 1T | WARN | selected_series=0; near_miss=0; valid_intervals=0; impact_count=5 | >= 3 ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно |
| размеченные кадры | OK | found=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png']; expected=['track_validate_start.png', 'track_validate_mid.png', 'track_validate_end.png', 'track_validate_impact.png'] | 4 кадра: start/mid/end/impact |

**Итог: WARN**
