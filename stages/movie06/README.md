# Высотная фаза удара, 1T и МНК `1/f²` от `cos φ`

Этап `stages/movie06` пересчитывает фазу удара **по высоте стола**, а не по
временам. Используются все 13 видео [`stages/movie04`](../movie04/README.md)
и 12 опубликованных 1T-ударов [`movie02_exp`](../movie02_exp/README.md).

Главное правило: **везде `φ` — это новая высотная фаза**. Старая время-фаза
(`phase_time_deg`) используется только для диагностической сверки.
Шарик во всех экспериментах — **резиновый** (уточнение пользователя);
стальной шарик из ТЗ в этих данных не использовался.

## Метод

1. Высота `z(t)` — измеренная `z_table_mm` из `measurements.csv`.
2. Hampel: окно `k=2`, порог `3·1.4826·MAD`, NaN-aware.
3. Медленный тренд Savitzky–Golay (`≈2.2·T`, poly 2), `z_detr = z − trend`.
4. Циклы — между переходами `z_detr` снизу вверх через ноль.
5. Амплитуда цикла:

```text
A = (max z_detr − min z_detr) / 2
```

6. Высота удара `h` — интерполяция `z_detr` на `t_video`.
7. Фаза:

```text
h = A · sin φ
cos φ = sign(v_table) · sqrt(1 − (h/A)²)
φ = atan2(h/A, cos φ) mod 360°
```

`0°` — среднее положение при движении вверх, как в проекте ранее.

8. Частота: `f = 16 / T_cycle` (замедление 16×).

## 1T

Строгий критерий: у удара **оба** соседних интервала удовлетворяют
`|Δt/T_avg − 1| < 0.10`. Для `movie02_exp` 12 ударов считаются
опубликованными 1T-точками. 1T-фильтр использует только времена, не фазу.

## QC амплитуды

Точки с неадекватной по порядку амплитудой не входят в суммарную обработку,
но остаются в мастер-CSV с `used_main=0`. Критерии: `A < 0.2 мм`,
`A > 50 мм`, `A/A_med > 10` или `< 0.1`, `A/A_expected > 10` или `< 0.1`,
`A/A_fit > 10` или `< 0.1`, `|h/A| > 1.10`, невалидный цикл.
Дополнительно Hampel `k=3` применяется к ряду амплитуд.

## Единый CSV

[`cad/all_points.csv`](./cad/all_points.csv) — единственный поточечный
мастер-файл: 1175 строк, 64 колонки. В нём есть все удары, включая
исключённые, флаги QC и интервальные величины `dt_left/right`,
`ratio_left/right`, `is_1t_left/right`.

Ключевой фильтр для всех графиков, МНК и heatmap:

```text
used_main == 1
```

## Результаты

| Показатель | Значение |
|---|---:|
| Всего ударов | 1175 |
| `used_main=1` | 1122 |
| Исключено | 53 |
| 1T strict (оба соседа) | 62 |
| 1T main (strict + published) | 68 |
| 1T any-side (диагностика) | 398 |
| МНК all, `cos φ ≥ 0` | n=809, `r=−0.0496`, `R²=0.0025` |
| МНК 1T, `cos φ ≥ 0` | n=58, `r=−0.0992`, `R²=0.0098` |
| Heatmap all, 7…11 Гц | 1050 |
| Heatmap 1T, 7…11 Гц | 61 |

МНК в координатах `y = 1/f²`, `x = cos φ`:

```text
all: 1/f² = −0.0004907·cos φ + 0.0135742
1T:  1/f² = −0.0015456·cos φ + 0.0147114
```

Для 1T дополнительно построен обратный график `cos φ` от `1/f²`:

```text
1T: cos φ = −6.3690·(1/f²) + 0.8578
n = 58, r = −0.0992, R² = 0.0098
```

Связь слабая и отрицательная; простая линейная модель в этих координатах
не подтверждается.

## e(v_rel) для новых φ

По независимому пересчёту `e` из `movie05/e_recalc_all/all_impacts.csv`
и новым высотным `φ` из `all_points.csv`, только `used_main=1`, `e < 1`:

| Группа | n | a | b | r | R² |
|---|---:|---:|---:|---:|---:|
| `cos φ > 0` (стол вверх) | 88 | −0.520 | 0.899 | −0.455 | 0.207 |
| `cos φ < 0` (стол вниз) | 18 | −0.877 | 1.249 | −0.475 | 0.226 |

Исключено: `e ≥ 1` — 11, QC — 6, `cos φ = 0` — 2. Матчинг
`(video, impact_id)`: 125 из 125.

Дополнительно — разбиение по знаку знаковой фазы
`phase_signed = ((φ+180) mod 360) − 180`:

| Группа | n | a | b | r | R² |
|---|---:|---:|---:|---:|---:|
| `φ > 0` | 49 | −0.608 | 0.958 | −0.530 | 0.281 |
| `φ < 0` | 59 | −0.590 | 1.002 | −0.457 | 0.209 |

Файлы:
[`fig/e_vs_vrel_newphi.svg`](./fig/e_vs_vrel_newphi.svg),
[`pic/e_vs_vrel_newphi.png`](./pic/e_vs_vrel_newphi.png),
[`cad/e_vs_vrel_newphi.csv`](./cad/e_vs_vrel_newphi.csv),
[`cad/e_vs_vrel_newphi_summary.json`](./cad/e_vs_vrel_newphi_summary.json),
[`fig/e_vs_vrel_phi_sign.svg`](./fig/e_vs_vrel_phi_sign.svg),
[`cad/e_vs_vrel_phi_sign.csv`](./cad/e_vs_vrel_phi_sign.csv),
[`cad/e_vs_vrel_phi_sign_summary.json`](./cad/e_vs_vrel_phi_sign_summary.json).

## Карта режимов Δt/T

`ratio = Δt/T_avg` — число периодов стола между ударами. Проверены
режимы `0.25, 0.5, 1, 2, 4` при условии, что **оба** соседних интервала
попадают в ±10 % около `qT`.

| Режим | both ±10 % | both ±5 % | одна сторона ±10 % |
|---|---:|---:|---:|
| 0.25T | 1 | 1 | 63 |
| 0.5T | 1 | 1 | 45 |
| **1T** | **56** | **21** | **372** |
| 2T | 10 | 4 | 208 |
| 4T | 4 | 2 | 78 |

Всего 1110 ударов `movie04`, 1097 интервалов. Есть диагональный кластер
1T–1T и переходы 1T–2T / 2T–1T.

- [`fig/hist_dt_over_T.svg`](./fig/hist_dt_over_T.svg);
- [`fig/mode_map_both_sides.svg`](./fig/mode_map_both_sides.svg);
- [`fig/mode_map_2d.svg`](./fig/mode_map_2d.svg) — тепловая карта
  (логарифмический масштаб);
- [`fig/mode_map_2d_linear.svg`](./fig/mode_map_2d_linear.svg) — тепловая
  карта в линейном масштабе;
- [`fig/mode_map_continuous.svg`](./fig/mode_map_continuous.svg) —
  непрерывная карта `r_left` от `r_right`, точки без соединения;
- [`fig/mode_map_continuous_linear.svg`](./fig/mode_map_continuous_linear.svg) —
  она же в линейном масштабе;
- [`fig/mode_map_points.svg`](./fig/mode_map_points.svg) —
  только точки, без плотности/heatmap;
- [`fig/mode_map_points_linear.svg`](./fig/mode_map_points_linear.svg) —
  точки в линейном масштабе;
- [`fig/mode_map_by_video.svg`](./fig/mode_map_by_video.svg);
- [`cad/mode_map_impacts.csv`](./cad/mode_map_impacts.csv);
- [`cad/mode_map_intervals.csv`](./cad/mode_map_intervals.csv);
- [`cad/mode_map_summary.json`](./cad/mode_map_summary.json).

## Return map фазы

Для 1110 ударов `movie04` построены пары соседних ударов:
`φ_i` → `φ_{i+1}` (1097 пар). Точки не соединяются, диагональ `y=x` —
опорная линия.

- `|Δφ| < 10°`: **11.2 %** всех пар;
- у 1T-точек: **35.7 %**;
- у остальных: **9.9 %**.

1T чаще возвращается в ту же фазу, но диагональ не идеальная:
сказываются негармоничность стола, дрейф частоты и высотная фаза.

Версия по **время-фазе** (`phase_time_deg`) убирает часть пиков на
90°/270°, которые возникают из-за `|h/A| → 1`:

| Версия | около 90° ±5° | около 270° ±5° |
|---|---:|---:|
| Высотная фаза | 45 | 51 |
| Время-фаза | 17 | 30 |

- [`fig/poincare_return_phase.svg`](./fig/poincare_return_phase.svg) —
  высотная фаза;
- [`fig/poincare_return_phase_time.svg`](./fig/poincare_return_phase_time.svg) —
  время-фаза;
- [`fig/poincare_phase_hist_compare.svg`](./fig/poincare_phase_hist_compare.svg) —
  сравнение гистограмм;
- [`cad/poincare_return_phase.csv`](./cad/poincare_return_phase.csv),
  [`cad/poincare_return_phase_time.csv`](./cad/poincare_return_phase_time.csv);
- [`cad/poincare_return_phase_summary.json`](./cad/poincare_return_phase_summary.json),
  [`cad/poincare_return_phase_time_summary.json`](./cad/poincare_return_phase_time_summary.json).

## video9: `v_ball_pre` от фазы

Дискретная ломаная по 70 ударам `video9`: `φ` (время-фаза) и скорость
шарика перед ударом. Соседние удары соединены; линия рвётся на переходах
фазы и временных разрывах.

- 67 скоростей — напрямую, 2 — из `e_recalc_all`, 1 — экстраполяция;
- 7 сегментов;
- `v = −0.930…−0.086 м/с`.

- [`fig/video9_v_pre_vs_phase_polyline.svg`](./fig/video9_v_pre_vs_phase_polyline.svg);
- [`cad/video9_v_pre_vs_phase_polyline.csv`](./cad/video9_v_pre_vs_phase_polyline.csv);
- [`cad/video9_v_pre_vs_phase_polyline_summary.json`](./cad/video9_v_pre_vs_phase_polyline_summary.json).

## video9: Poincaré section и фазовые портреты

- `fig/video9_poincare_zv_phi0.svg` — сечение `(z_ball−z_table,
  v_ball−v_table)` при `φ=0`: 250 точек, 48 пропусков.
- `fig/video9_phase_portrait_table_ball.svg` — фазовые портреты стола и
  шарика в окне `40…50 с`, 5 ударов.

Файлы:

- [`fig/video9_poincare_zv_phi0.svg`](./fig/video9_poincare_zv_phi0.svg);
- [`cad/video9_poincare_zv_phi0.csv`](./cad/video9_poincare_zv_phi0.csv);
- [`cad/video9_poincare_zv_phi0_summary.json`](./cad/video9_poincare_zv_phi0_summary.json);
- [`fig/video9_phase_portrait_table_ball.svg`](./fig/video9_phase_portrait_table_ball.svg);
- [`cad/video9_phase_portrait_table_ball_summary.json`](./cad/video9_phase_portrait_table_ball_summary.json).

## Poincaré section video8 / video10

Сечение `(z_ball−z_table, v_ball−v_table)` при `φ=0`:

| Видео | Переходов | Точек | Пропущено |
|---|---:|---:|---:|
| video8 | 223 | 223 | 0 |
| video10 | 132 | 131 | 1 |
| video9 | 298 | 250 | 48 |

- [`fig/poincare_zv_video8_video10.svg`](./fig/poincare_zv_video8_video10.svg);
- [`fig/video8_poincare_zv_phi0.svg`](./fig/video8_poincare_zv_phi0.svg);
- [`fig/video10_poincare_zv_phi0.svg`](./fig/video10_poincare_zv_phi0.svg);
- [`cad/video8_poincare_zv_phi0.csv`](./cad/video8_poincare_zv_phi0.csv);
- [`cad/video10_poincare_zv_phi0.csv`](./cad/video10_poincare_zv_phi0.csv).

## Poincaré section для всех видео

Сетка 4×4:
[`fig/poincare_zv_all_videos.svg`](./fig/poincare_zv_all_videos.svg).

В каждой панели — `(z_ball−z_table, v_ball−v_table)` при `φ=0`;
панели отсортированы по средней реальной частоте `f=16/T`.
Персональные файлы: `fig/videoN_poincare_zv_phi0.svg`,
`cad/videoN_poincare_zv_phi0.csv`, `summary.json`.

## Impact map для всех видео

`v_ball_pre` от время-фазы удара для `video1…video13`, сетка 4×4.
Ось фазы — `0…360°`. Панели отсортированы по **средней частоте**
(возрастание).

- 1163 удара, 1161 построен;
- скорости: 1054 напрямую, 105 экстраполяция, 4 из `e_recalc`;
- красные × — экстраполяция.

- [`fig/impact_map_v_before_phi_all_videos.svg`](./fig/impact_map_v_before_phi_all_videos.svg);
- [`fig/impact_map_heatmap_all.svg`](./fig/impact_map_heatmap_all.svg);
- [`fig/impact_map_heatmap_by_video_sorted.svg`](./fig/impact_map_heatmap_by_video_sorted.svg);
- [`cad/impact_map_v_before_phi.csv`](./cad/impact_map_v_before_phi.csv);
- [`cad/impact_map_v_before_phi_summary.json`](./cad/impact_map_v_before_phi_summary.json).

## Карта режимов для всех видео

`r_left × r_right` по каждому видео, цвет — локальная плотность.
Панели отсортированы по средней частоте:
`video8, video10, video7, video11, video2, video12, video3, video4,
video6, video1, video13, video5, video9`.

- [`fig/mode_map_all_videos_density.svg`](./fig/mode_map_all_videos_density.svg);
- [`fig/mode_map_all_videos_heatmap.svg`](./fig/mode_map_all_videos_heatmap.svg) —
  тепловая карта, каждая панель нормирована на своё N;
- [`fig/mode_map_stable_freq_heatmap.svg`](./fig/mode_map_stable_freq_heatmap.svg) —
  только видео с `CV(f) ≤ 7.5 %`: video7, video2, video4, video13, video5;
- [`fig/mode_map_stable_plus_segments_heatmap.svg`](./fig/mode_map_stable_plus_segments_heatmap.svg) —
  9 видео: стабильные полностью, отсеянные — только stable-участки;
  исключены video1, video6, video7, video12;
- [`fig/mode_map_stable_plus_segments_density.svg`](./fig/mode_map_stable_plus_segments_density.svg) —
  то же, но точки с окрасом по плотности (KDE, нормировка внутри панели);
- [`fig/mode_map_stable_plus_segments_chronology.svg`](./fig/mode_map_stable_plus_segments_chronology.svg) —
  та же выборка, но цвет — **хронология внутри панели** (0 — начало,
  1 — конец), без плотности;
- [`cad/mode_map_all_videos_heatmap.csv`](./cad/mode_map_all_videos_heatmap.csv);
- [`cad/mode_map_stable_freq_heatmap.csv`](./cad/mode_map_stable_freq_heatmap.csv);
- [`cad/mode_map_all_videos_density_summary.json`](./cad/mode_map_all_videos_density_summary.json);
- [`cad/mode_map_all_videos_heatmap_summary.json`](./cad/mode_map_all_videos_heatmap_summary.json);
- [`cad/mode_map_stable_freq_heatmap_summary.json`](./cad/mode_map_stable_freq_heatmap_summary.json).

### Бифуркационная диаграмма периода от Γ

Аналог measured bifurcation diagram из nldlab:

- X — `Γ = A_fixed·ω²/g`, `A_fixed = 5 мм` (половина полного хода);
- Y — период между соседними ударами в реальном времени, `dt_right/16`;
- `used_main=1`;
- отброшены интервалы вне `0.1 ≤ Δt/T ≤ 4` и `Γ>4.5`;
- `video6` исключён.

Файлы:

- [`fig/bifurcation_periods.svg`](./fig/bifurcation_periods.svg);
- [`pic/bifurcation_periods.png`](./pic/bifurcation_periods.png);
- [`cad/bifurcation_periods.csv`](./cad/bifurcation_periods.csv);
- [`cad/bifurcation_periods_summary.json`](./cad/bifurcation_periods_summary.json).

### Бифуркационная диаграмма только периодов от f

Так как амплитуда зафиксирована `A=5 мм`, второй вариант — только
периоды от частоты:

- X — `f = 16/T`, Гц;
- Y — период между ударами, реальное время `dt_right/16`;
- `used_main=1`;
- отброшены интервалы вне `0.1 ≤ Δt/T ≤ 4`;
- `video6` исключён.

Файлы:

- [`fig/bifurcation_periods_vs_f.svg`](./fig/bifurcation_periods_vs_f.svg);
- [`pic/bifurcation_periods_vs_f.png`](./pic/bifurcation_periods_vs_f.png);
- [`cad/bifurcation_periods_vs_f.csv`](./cad/bifurcation_periods_vs_f.csv);
- [`cad/bifurcation_periods_vs_f_summary.json`](./cad/bifurcation_periods_vs_f_summary.json).

### Только строгий 1T (оба соседних интервала)

Отдельный вариант: только удары с `one_t_strict_main=1`, то есть **оба**
соседних интервала `|Δt/T−1|≤0.10`.

- X — `f = 16/T`, Гц;
- Y — период между ударами, реальное время;
- точек: **62**;
- `video6` исключён;
- амплитуда `A=5 мм` фиксирована.

Файлы:

- [`fig/bifurcation_periods_vs_f_1t.svg`](./fig/bifurcation_periods_vs_f_1t.svg);
- [`pic/bifurcation_periods_vs_f_1t.png`](./pic/bifurcation_periods_vs_f_1t.png);
- [`cad/bifurcation_periods_vs_f_1t.csv`](./cad/bifurcation_periods_vs_f_1t.csv);
- [`cad/bifurcation_periods_vs_f_1t_summary.json`](./cad/bifurcation_periods_vs_f_1t_summary.json).

### Линеаризация строгого 1T: period = 1/f

Для строгого 1T ожидается `period_real ≈ 1/f`, то есть точки около `y=x`.

МНК:

```text
period = 0.9838·(1/f) + 0.00134
n=62, r=0.9341, R²=0.8726
```

Медианное относительное отклонение от `1/f`: **3.8 %**.

Файлы:

- [`fig/bifurcation_periods_vs_f_1t_linear.svg`](./fig/bifurcation_periods_vs_f_1t_linear.svg);
- [`pic/bifurcation_periods_vs_f_1t_linear.png`](./pic/bifurcation_periods_vs_f_1t_linear.png);
- [`cad/bifurcation_periods_vs_f_1t_linear_summary.json`](./cad/bifurcation_periods_vs_f_1t_linear_summary.json).

## Плотность 1T-ударов по частоте

`P_1T(f) = N_1T(f) / N_all(f)`.

Основная кривая — `one_t_any_raw` (1T хотя бы с одной стороны);
строгий `both` слишком редкий для устойчивой формы и показан
диагностически.

Результат:

- плотность 1T растёт к `8…9 Гц` и падает после ~`9.5–10 Гц`;
- логистическая `f50 = 9.90 Гц`;
- интервал перехода **9.61…10.18 Гц**;
- ожидание `Γ=2` даёт `f ≈ 9.97 Гц`.

Файлы:

- [`fig/one_t_fraction_vs_f.svg`](./fig/one_t_fraction_vs_f.svg);
- [`pic/one_t_fraction_vs_f.png`](./pic/one_t_fraction_vs_f.png);
- [`cad/one_t_fraction_vs_f.csv`](./cad/one_t_fraction_vs_f.csv);
- [`cad/one_t_fraction_vs_f_summary.json`](./cad/one_t_fraction_vs_f_summary.json).

## Проверка period-doubling vs 2T spacing

Проверка через средний период двух интервалов, чтобы разрешить
асимметрию `T−δ`, `T+δ`:

- троек, прошедших по `r_avg` и диапазону: **214**;
- по базовым q: 0.5T — 27, **1T — 147**, 2T — 35, 4T — 5;
- **period-2 по фазе: 26** (0.5T — 6, **1T — 17**, 2T — 3, 4T — 0);
- **period-2, подтверждённый скоростью: 4** (все q=1);
- `video8` — 7 кандидатов, `video2`/`video3` — по 3, остальные меньше.

- [`fig/period2_check.svg`](./fig/period2_check.svg) — только q-фильтр;
- [`fig/period2_check_all_triples.svg`](./fig/period2_check_all_triples.svg) —
  **все 1135 троек без отсева по q**; phase candidate 81, near q 29;
- [`fig/phase_step_vs_ravg.svg`](./fig/phase_step_vs_ravg.svg) —
  `Δφ = φ(i+1)−φ(i)` от `r_avg`: промежуточные сдвиги фазы;
  72 % троек имеют `20°<|Δφ|<160°`;
- [`cad/period2_check_triples.csv`](./cad/period2_check_triples.csv);
- [`cad/period2_check_all_triples.csv`](./cad/period2_check_all_triples.csv);
- [`cad/period2_check_summary.json`](./cad/period2_check_summary.json);
- [`cad/period2_check_all_triples_summary.json`](./cad/period2_check_all_triples_summary.json);
- [`fig/hist_dphi_ravg1.svg`](./fig/hist_dphi_ravg1.svg) —
  гистограмма `φ_i−φ_{i+1}` при `r_avg≈1`: 186 троек, медиана −4.4°,
  `|Δφ|<10°` только 13.4 %;
- [`cad/hist_dphi_ravg1.csv`](./cad/hist_dphi_ravg1.csv);
- [`cad/hist_dphi_ravg1_summary.json`](./cad/hist_dphi_ravg1_summary.json);
- [`fig/heatmap_ravg_dphi_freq.svg`](./fig/heatmap_ravg_dphi_freq.svg) —
  тепловые карты с `f` по второй оси: `r_avg×f` (все) и
  `Δφ×f` при `r_avg≈1`;
- [`cad/heatmap_ravg_dphi_freq.csv`](./cad/heatmap_ravg_dphi_freq.csv);
- [`cad/heatmap_ravg_dphi_freq_summary.json`](./cad/heatmap_ravg_dphi_freq_summary.json);
- [`fig/hist_ravg_all_triples.svg`](./fig/hist_ravg_all_triples.svg) —
  **отдельная** гистограмма числа троек от `r_avg` (все 1135 троек,
  медиана 1.451);
- [`cad/hist_ravg_all_triples.csv`](./cad/hist_ravg_all_triples.csv);
- [`cad/hist_ravg_all_triples_summary.json`](./cad/hist_ravg_all_triples_summary.json);
- [`fig/heatmap_hist_ravg_freq.svg`](./fig/heatmap_hist_ravg_freq.svg) —
  тепловая карта той же гистограммы с частотой по второй оси
  (`r_avg` × `f`, 1105 троек в `f=6…12 Гц`);
- [`cad/heatmap_hist_ravg_freq.csv`](./cad/heatmap_hist_ravg_freq.csv);
- [`cad/heatmap_hist_ravg_freq_summary.json`](./cad/heatmap_hist_ravg_freq_summary.json).

## Файлы

- [`cad/all_points.csv`](./cad/all_points.csv) — мастер-данные;
- [`cad/summary.json`](./cad/summary.json) — счётчики, Hampel, QC, проверки;
- [`cad/ols_summary.json`](./cad/ols_summary.json) — МНК all/1T;
- [`cad/heatmap_phase_freq.csv`](./cad/heatmap_phase_freq.csv) — counts;
- [`cad/heatmap_phase_freq_summary.json`](./cad/heatmap_phase_freq_summary.json);
- [`cad/phase_validation_summary.json`](./cad/phase_validation_summary.json);
- [`cad/amplitude_qc_summary.json`](./cad/amplitude_qc_summary.json);
- [`fig/phase_scheme.svg`](./fig/phase_scheme.svg) — схема высотной фазы;
- [`fig/e_vs_vrel_newphi.svg`](./fig/e_vs_vrel_newphi.svg) —
  `e(v_rel)` для новых `φ`, `cos φ > 0` и `cos φ < 0`;
- [`fig/invf2_vs_cosphi_all_and_1t.svg`](./fig/invf2_vs_cosphi_all_and_1t.svg) —
  все точки и 1T;
- [`fig/ols_invf2_vs_cosphi_all.svg`](./fig/ols_invf2_vs_cosphi_all.svg) —
  МНК для всех точек;
- [`fig/ols_invf2_vs_cosphi_1t.svg`](./fig/ols_invf2_vs_cosphi_1t.svg) —
  МНК для 1T;
- [`fig/1t_cos_vs_invf2.svg`](./fig/1t_cos_vs_invf2.svg) —
  1T: `cos φ` от `1/f²` (обратные оси);
- [`fig/heatmap_phase_freq_all.svg`](./fig/heatmap_phase_freq_all.svg),
  [`fig/heatmap_phase_freq_1t.svg`](./fig/heatmap_phase_freq_1t.svg),
  [`fig/heatmap_phase_freq_all_vs_1t.svg`](./fig/heatmap_phase_freq_all_vs_1t.svg);
- [`fig/phase_height_vs_time.svg`](./fig/phase_height_vs_time.svg) —
  диагностика `φ_h` vs `φ_t`;
- [`fig/amplitude_qc.svg`](./fig/amplitude_qc.svg) — QC амплитуды;
- [`Report.md`](./Report.md) — итоговый отчёт и стоимость;
- [`LiteratureReview.md`](./LiteratureReview.md) — обзор статей,
  объясняющих диаграммы, и что добавить в проект;
- [`Interview.md`](./Interview.md) — вопросы и решения.

## Запуск

```bash
cd stages/movie06
./cad/run.sh
```

Скрипт только читает `movie04`, `movie02` и `movie02_exp`, а пишет только
внутри `stages/movie06`.
