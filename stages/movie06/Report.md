# Отчёт по этапу movie06

Дата: 2026-12-11  
Этап: `stages/movie06`  
Задача: пересчитать фазу удара по высоте стола, отсеять 1T, построить
`1/f²` от `cos φ`, МНК и heatmap фазы от частоты.  
Вопросы и решения: [Interview.md](./Interview.md)

## 1. Что требовалось

1. Работать в папке `movie6` (создан `stages/movie06`).
2. Рассмотреть `movie4` и пересчитать все данные по другой формуле фазы —
   не через времена, а через высоты. Высота считается гармонической:
   `h = A·sin φ`, `A` — измеренная на видео, не теоретическая.
   Схема фазы: `0°` — среднее положение, движение вверх; далее
   `0→90→180→270→360°`.
3. Отсеять 1-периоды: разность времён соседних ударов отличается от периода
   стола менее чем на 10%. По уточнению пользователя — **строго оба**
   соседних интервала.
4. Построить `1/f²` от `cos φ` для 1T и всех точек.
5. Построить МНК-прямую; не использовать точки с `cos φ < 0`; отдельные
   графики и отдельные аппроксимации для 1T и всех точек.
6. Построить heatmap фазы от частоты; более тёплый цвет — больше точек.
7. Оформить отчёт.
8. Дополнительно: интерпретировать выбросы, где `A` неадекватна по порядку,
   и не включать их в суммарную обработку; все новые поточечные данные —
   в один большой CSV; применять Hampel.

## 2. Данные

| Источник | Ударов | Комментарий |
|---|---:|---|
| `stages/movie04/video1…video13` | 1163 | все удары полных прогонов |
| `stages/movie02_exp` | 12 | три опубликованные 1T-серии S1, S2, S3 |
| **Итого** | **1175** | |

Для `movie04` высота `z(t)` — `z_table_mm` из `cad/measurements.csv`;
удары — `cad/impacts.csv`. Для `movie02_exp` высота берётся из
`stages/movie02/cad/measurements.csv`, времена и `z_table` — из
`series_impacts.csv`.

**Везде `φ` — новая высотная фаза** (`phase_deg`). Старая время-фаза
(`phase_time_deg`) используется только для диагностической сверки.

## 3. Метод

### 3.1. Hampel и тренд

Hampel: окно `k=2` (5 отсчётов), NaN-aware, замена только при

```text
|z[i] − median(window)| > 3 · 1.4826 · MAD(window)
```

Далее медленный тренд Savitzky–Golay с окном `≈2.2·T` и полиномом 2:

```text
z_detr(t) = z_clean(t) − trend(t)
```

Циклы — между соседними переходами `z_detr` снизу вверх через ноль.
Валидный цикл: `T ∈ 1…3 с` видео, не менее 10 кадров,
`valid_frac ≥ 0.50`, `interp_frac ≤ 0.25`.

### 3.2. Амплитуда и высотная фаза

Для каждого цикла:

```text
A = (max z_detr − min z_detr) / 2
h = z_detr(t_impact)
s = h / A
cos φ = sign(v_table) · sqrt(1 − s²)
φ = atan2(s, cos φ) mod 360°
```

`0°` — переход снизу вверх через среднее (`h=0`, `v_table>0`).
`A` — измеренная на видео, не теоретическая. Дополнительно считается
`A_fit` по гармоническому фиту — только для контроля.

Схема: [`fig/phase_scheme.svg`](./fig/phase_scheme.svg) —
`h/A=sin φ`, `cos φ` и знак движения.

Частота: `f = 16 / T_cycle` (официальное замедление 16×).

### 3.3. Строгий 1T

Для каждого видео удары сортируются по времени. Для соседних `i, i+1`:

```text
dt = t[i+1] − t[i]
T_avg = (T[i] + T[i+1]) / 2
ratio = dt / T_avg
```

Интервал 1T при `|ratio − 1| < 0.10`. Удар — 1T-точка, только если **и
левый, и правый** интервалы 1T. Для `movie02_exp` 12 ударов считаются
опубликованными 1T-точками.

1T-фильтр использует только времена и периоды; высотная фаза в нём не
участвует.

### 3.4. QC амплитуды

Точка остаётся в мастер-CSV, но получает `used_main=0`, если:

| Код | Условие |
|---|---|
| `bad_cycle` | невалидный цикл: период, кадры, `valid_frac`, `interp_frac` |
| `amp_abs` | `A < 0.2 мм` или `A > 50 мм` |
| `amp_vs_median` | `A/A_med > 10` или `< 0.1` |
| `amp_vs_expected` | `A/A_expected > 10` или `< 0.1` |
| `amp_vs_fit` | `A/A_fit > 10` или `< 0.1` |
| `amp_hampel` | Hampel-флаг ряда `A` и `A/A_med > 5` или `< 0.2` |
| `h_over_A` | `|h/A| > 1.10` |
| `no_cycle`, `no_v_sign` | нет цикла/знака скорости |

`A_expected` берётся из `summary.json` как `table_stroke_mm/2`, но только
если она согласуется с медианой видео в пределах `0.25…4`; иначе
используется `A_med` (`A_expected_source=median_fallback`). Это убирает
ложные срабатывания там, где паспортный ход в `summary.json` расходится
с фактическим треком (например, `video2`: 46.38 мм против `A_med` 8.69 мм).

Дополнительно Hampel `k=3` применяется к временному ряду амплитуд; он даёт
флаг локального выброса, но исключает только при сильном отличии от
медианы.

## 4. Результаты

### 4.1. Общие счётчики

| Показатель | Значение |
|---|---:|
| Всего ударов | 1175 |
| `used_main=1` | 1122 |
| Исключено | 53 |
| 1T strict raw | 62 |
| 1T strict main | 62 |
| 1T published (`movie02_exp`) | 12 |
| 1T main (strict + published) | 68 |
| 1T any-side (диагностика) | 398 |

Причины исключения:

| Причина | Точек |
|---|---:|
| `h_over_A` | 29 |
| `bad_cycle` | 17 |
| `amp_vs_median` | 2 |
| `amp_vs_expected` | 3 |
| `no_cycle` | 2 |
| **Итого** | **53** |

Hampel заменил **9** кадров из 136 697; все 9 — в `movie02`. В 13 видео
`movie04` замен 0: `z_table_mm` там уже сглажен и выбросов по критерию
`3·MAD` не содержит. Это не отменяет Hampel — он применён, но менять
нечего.

### 4.2. По видео

| Видео | Ударов | used | искл. | 1T strict main | 1T main | A_med, мм | A_expected, мм | Hampel |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| video1 | 101 | 94 | 7 | 3 | 3 | 9.530 | 21.707 | 0 |
| video2 | 94 | 89 | 5 | 2 | 2 | 8.687 | 8.687 | 0 |
| video3 | 89 | 89 | 0 | 4 | 4 | 10.076 | 20.286 | 0 |
| video4 | 54 | 53 | 1 | 4 | 4 | 8.221 | 7.971 | 0 |
| video5 | 35 | 32 | 3 | 3 | 3 | 4.846 | 6.753 | 0 |
| video6 | 44 | 41 | 3 | 0 | 0 | 7.051 | 10.976 | 0 |
| video7 | 174 | 169 | 5 | 3 | 3 | 7.519 | 9.578 | 0 |
| video8 | 132 | 123 | 9 | 9 | 9 | 12.489 | 16.409 | 0 |
| video9 | 70 | 67 | 3 | 4 | 4 | 6.388 | 13.116 | 0 |
| video10 | 83 | 83 | 0 | 10 | 10 | 9.803 | 22.724 | 0 |
| video11 | 89 | 79 | 10 | 7 | 7 | 6.589 | 11.767 | 0 |
| video12 | 105 | 98 | 7 | 4 | 4 | 4.972 | 10.493 | 0 |
| video13 | 93 | 93 | 0 | 3 | 3 | 9.947 | 15.376 | 0 |
| movie02 | 12 | 12 | 0 | 6 | 12 | 12.275 | 12.347 | 9 |
| **Σ** | **1175** | **1122** | **53** | **62** | **68** | | | **9** |

`video6` — диагностическое: свободного полёта нет; 1T strict там 0.

### 4.3. Амплитудные выбросы

Порядковые выбросы исключены из суммарной обработки. Топ исключённых:

| Видео | Удар | A, мм | A_med, мм | A_expected, мм | Причина |
|---|---:|---:|---:|---:|---|
| video9 | 46 | 0.380 | 6.388 | 13.116 | `bad_cycle` |
| video1 | 101 | 0.763 | 9.530 | 21.707 | `amp_vs_median` |
| video9 | 18 | 0.502 | 6.388 | 13.116 | `bad_cycle` |
| video11 | 36 | 0.567 | 6.589 | 11.767 | `bad_cycle` |
| video11 | 26 | 0.581 | 6.589 | 11.767 | `amp_vs_median` |
| video12 | 86 | 0.691 | 4.972 | 10.493 | `amp_vs_expected` |
| video11 | 71 | 0.778 | 6.589 | 11.767 | `amp_vs_expected` |
| video11 | 27 | 0.946 | 6.589 | 11.767 | `amp_vs_expected` |
| video11 | 25 | 1.247 | 6.589 | 11.767 | `h_over_A` |
| video1 | 3 | 3.752 | 9.530 | 21.707 | `bad_cycle` |

Трактовка: это не физические амплитуды, а сбои цикла/трека. Если `A`
занижена на порядок, `s=h/A` уходит в `±1`, и точка искусственно падает
в `cos φ≈0`; если завышена — `s≈0`, и точка падает в `cos φ≈±1`. Поэтому
такие точки не должны попадать в МНК и heatmap. Они остаются в
[`cad/all_points.csv`](./cad/all_points.csv) с `used_main=0` и
`exclude_reason`.

### 4.4. Сверка `φ_h` с время-фазой

Старая время-фаза пересчитана по тем же переходам и используется только
для контроля:

| Показатель | Значение |
|---|---:|
| n | 1122 |
| медиана `|φ_h − φ_t|` | 5.38° |
| p95 `|φ_h − φ_t|` | 48.80° |
| максимум | 139.44° |
| `|Δφ| < 10°` | 65.3 % |
| `|Δφ| < 20°` | 81.3 % |

Медиана 5.4° подтверждает, что высотная фаза согласована со старой
схемой. Хвост до 49° — следствие негармоничности хода, шума трека и того,
что `A=(max−min)/2` является локальной, а не глобальной амплитудой.

### 4.5. МНК `1/f²` от `cos φ`

В МНК входят только точки с `cos φ ≥ 0`; точки с `cos φ < 0` показаны,
но не участвуют.

| Набор | n | a, с² | b, с² | r | R² | resid std, с² |
|---|---:|---:|---:|---:|---:|---:|
| Все точки | 809 | **−0.0004907** | 0.0135742 | **−0.0496** | 0.0025 | 0.00318 |
| 1T | 58 | **−0.0015456** | 0.0147114 | **−0.0992** | 0.0098 | 0.00361 |

Уравнения:

```text
все: 1/f² = −0.0004907·cos φ + 0.0135742
1T:  1/f² = −0.0015456·cos φ + 0.0147114
```

Связь слабая и отрицательная. Простая линейная модель `1/f² = C·cos φ`
в этих данных не подтверждается: `R²` = 0.0025 для всех точек и 0.0098
для 1T. Это согласуется с выводом предыдущих этапов о том, что простая
1T-формула не описывает данные.

Дополнительно для 1T построен график в обратных осях — `cos φ` от `1/f²`:

```text
1T: cos φ = −6.3690·(1/f²) + 0.8578
n = 58, r = −0.0992, R² = 0.0098, resid std = 0.2319
```

Файл: [`fig/1t_cos_vs_invf2.svg`](./fig/1t_cos_vs_invf2.svg).

Файлы:

- [`fig/invf2_vs_cosphi_all_and_1t.svg`](./fig/invf2_vs_cosphi_all_and_1t.svg) —
  все точки и 1T без линий;
- [`fig/ols_invf2_vs_cosphi_all.svg`](./fig/ols_invf2_vs_cosphi_all.svg) —
  МНК для всех точек;
- [`fig/ols_invf2_vs_cosphi_1t.svg`](./fig/ols_invf2_vs_cosphi_1t.svg) —
  МНК для 1T;
- [`fig/1t_cos_vs_invf2.svg`](./fig/1t_cos_vs_invf2.svg) —
  1T: `cos φ` от `1/f²` (обратные оси);
- [`cad/ols_summary.json`](./cad/ols_summary.json) — коэффициенты и проверки.

### 4.6. Heatmap фазы от частоты

Оси: `f = 7…11 Гц`, 16 бинов по 0.25 Гц; знаковая фаза
`((φ+180) mod 360)−180`, 24 бина по 15°. Цвет — количество точек,
`YlOrRd`; более тёплый цвет — больше точек, нулевые ячейки белые.

| Набор | Точек всего | В 7…11 Гц | Вне диапазона |
|---|---:|---:|---:|
| Все | 1122 | 1050 | 72 |
| 1T | 68 | 61 | 7 |

Файлы:

- [`fig/heatmap_phase_freq_all.svg`](./fig/heatmap_phase_freq_all.svg);
- [`fig/heatmap_phase_freq_1t.svg`](./fig/heatmap_phase_freq_1t.svg);
- [`fig/heatmap_phase_freq_all_vs_1t.svg`](./fig/heatmap_phase_freq_all_vs_1t.svg);
- [`cad/heatmap_phase_freq.csv`](./cad/heatmap_phase_freq.csv).

### 4.7. `e(v_rel)` для новых φ

По независимому пересчёту `e` из
`stages/movie05/e_recalc_all/all_impacts.csv` и новым высотным `φ`
из `all_points.csv`. Матчинг `(video, impact_id)` — 125 из 125.
Использованы только `used_main=1`, `e < 1`, конечные `cos φ` и
`approach_video`.

```text
v_rel = approach_video · 16 / 1000, м/с
e = a · v_rel + b
```

Группы по новой фазе:

| Группа | n | a | b | r | R² | resid std |
|---|---:|---:|---:|---:|---:|---:|
| `cos φ > 0` (стол вверх) | 88 | −0.520 | 0.899 | −0.455 | 0.207 | 0.154 |
| `cos φ < 0` (стол вниз) | 18 | −0.877 | 1.249 | −0.475 | 0.226 | 0.229 |

Из 125 событий: `e ≥ 1` исключено 11, QC-исключено 6,
`cos φ = 0` — 2 (на график не нанесены), итого 108 точек `e < 1`.
В обеих группах наклон отрицательный; на ходе вниз он круче, но выборка
меньше (`n=18`).

Дополнительно — разбиение по знаку знаковой фазы
`phase_signed = ((φ+180) mod 360) − 180`, то есть `φ > 0` и `φ < 0`:

| Группа | n | a | b | r | R² | resid std |
|---|---:|---:|---:|---:|---:|---:|
| `φ > 0` | 49 | −0.608 | 0.958 | −0.530 | 0.281 | 0.166 |
| `φ < 0` | 59 | −0.590 | 1.002 | −0.457 | 0.209 | 0.167 |

`φ = 0` в этой выборке нет. Обе зависимости отрицательные, у `φ > 0`
корреляция немного сильнее.

Файлы:

- [`fig/e_vs_vrel_newphi.svg`](./fig/e_vs_vrel_newphi.svg);
- [`pic/e_vs_vrel_newphi.png`](./pic/e_vs_vrel_newphi.png);
- [`cad/e_vs_vrel_newphi.csv`](./cad/e_vs_vrel_newphi.csv);
- [`cad/e_vs_vrel_newphi_summary.json`](./cad/e_vs_vrel_newphi_summary.json);
- [`fig/e_vs_vrel_phi_sign.svg`](./fig/e_vs_vrel_phi_sign.svg);
- [`pic/e_vs_vrel_phi_sign.png`](./pic/e_vs_vrel_phi_sign.png);
- [`cad/e_vs_vrel_phi_sign.csv`](./cad/e_vs_vrel_phi_sign.csv);
- [`cad/e_vs_vrel_phi_sign_summary.json`](./cad/e_vs_vrel_phi_sign_summary.json).

### 4.8. Карта режимов `Δt/T`

`ratio = Δt / T_avg`, где `T = 16/f` — локальный период стола в
видео-времени, `T_avg = (T_a+T_b)/2` для соседних ударов. Это
безразмерное число периодов стола между ударами: `1T` — один период,
`0.5T` — два удара за период, `2T` — через два периода.

Проверены режимы `q = 0.25, 0.5, 1, 2, 4`; для внутреннего удара
требовалось, чтобы **оба** соседних интервала попадали в окно около `qT`:

```text
|r_left/q − 1| ≤ 0.10  и  |r_right/q − 1| ≤ 0.10
```

| Режим | both ±10 % | both ±5 % | хотя бы одна сторона ±10 % |
|---|---:|---:|---:|
| 0.25T | 1 | 1 | 63 |
| 0.5T | 1 | 1 | 45 |
| **1T** | **56** | **21** | **372** |
| 2T | 10 | 4 | 208 |
| 4T | 4 | 2 | 78 |

Всего: 1110 ударов `movie04` (used_main=1), 1097 интервалов. Медиана
`ratio = 1.154`; `ratio > 5` — 84 интервала.

Выводы:

- **1T — доминирующий, но не единственный режим**: 56 строгих 1T-ударов
  (плюс 6 из `movie02_exp` — итого 62).
- Есть устойчивые 2T и 4T-режимы; 0.25T/0.5T встречаются как отдельные
  события, но не образуют длинных цепочек.
- 2D-карта `r_left × r_right` показывает диагональный кластер 1T–1T и
  переходы 1T–2T / 2T–1T; это и есть карта режимов, а не одна прямая.
- По видео: сильнее всего 1T выражен у `video10` (10), `video8` (9),
  `video11` (7); у `video6` — 0.

Файлы:

- [`fig/hist_dt_over_T.svg`](./fig/hist_dt_over_T.svg) — гистограмма
  `Δt/T` с линиями 0.25, 0.5, 1, 2, 4;
- [`fig/mode_map_both_sides.svg`](./fig/mode_map_both_sides.svg) — both
  sides по режимам;
- [`fig/mode_map_2d.svg`](./fig/mode_map_2d.svg) — карта
  `r_left × r_right` (2D-плотность, логарифмический масштаб);
- [`fig/mode_map_2d_linear.svg`](./fig/mode_map_2d_linear.svg) —
  та же тепловая карта в линейном масштабе `0…5`;
- [`fig/mode_map_continuous.svg`](./fig/mode_map_continuous.svg) —
  непрерывная карта: точки `r_left` от `r_right`, без соединения точек;
- [`fig/mode_map_continuous_linear.svg`](./fig/mode_map_continuous_linear.svg) —
  она же в линейном масштабе;
- [`fig/mode_map_points.svg`](./fig/mode_map_points.svg) —
  только точки, без плотности/heatmap;
- [`fig/mode_map_points_linear.svg`](./fig/mode_map_points_linear.svg) —
  точки в линейном масштабе;
- [`fig/mode_map_by_video.svg`](./fig/mode_map_by_video.svg) — режимы по
  видео;
- [`cad/mode_map_impacts.csv`](./cad/mode_map_impacts.csv),
  [`cad/mode_map_intervals.csv`](./cad/mode_map_intervals.csv),
  [`cad/mode_map_summary.json`](./cad/mode_map_summary.json).

### 4.9. Return map фазы `φ_{i+1}` от `φ_i`

Простая Poincaré-подобная карта: для каждого видео удары сортируются по
времени, и строятся пары соседних ударов:

```text
x = φ_i,  y = φ_{i+1}
```

Точки не соединяются; диагональ `y=x` — опорная линия. Если фаза
повторяется, точка лежит около диагонали; если ритм меняется — уходит
в сторону.

Факты:

- ударов `used_main=1` (movie04): **1110**;
- пар соседних ударов: **1097**;
- `|Δφ| < 10°`: **11.2 %** всех пар;
- медиана `|Δφ| = 61.3°`;
- у 1T-точек доля `|Δφ| < 10°` — **35.7 %**, у остальных — **9.9 %**.

То есть 1T-точки действительно чаще возвращаются в ту же фазу, но
диагональ далеко не идеальная: даже в 1T фаза «плавает» из-за
негармоничности стола, дрейфа частоты и высотной фазы. Это ещё один
аргумент, что 1T — не жёсткая периодическая орбита, а режим с
разбросом.

Дополнительно построена версия **по время-фазе** (`phase_time_deg`), без
особенности `h/A → ±1`:

| Версия | `|Δφ| < 10°` | 1T: `|Δφ| < 10°` | медиана `|Δφ|` |
|---|---:|---:|---:|
| Высотная фаза | 11.2 % | 35.7 % | 61.3° |
| Время-фаза | 10.7 % | 30.4 % | 63.3° |

Сравнение гистограмм фаз:

| Версия | около 90° ± 5° | около 270° ± 5° |
|---|---:|---:|
| Высотная фаза | 45 | 51 |
| Время-фаза | 17 | 30 |

То есть пики на 90°/270° в высотной фазе **частично артефакт**
параметризации `h/A`: при `|h/A| → 1` косинус близок к нулю, и фаза
«схлопывается» к 90°/270°. По время-фазе этих пиков заметно меньше.
Остаточная неравномерность (пики около 20–40° и 300–340°) уже похожа
на физическую/режимную.

Файлы:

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

### 4.10. video9: `v_ball_pre` от фазы, ломаная по соседним ударам

Для `video9` построена дискретная ломаная:

```text
x = φ (время-фаза удара)
y = v_ball_pre (реальное время, м/с; v<0 — вниз)
```

Соседние по времени удары соединены линией. Линия рвётся при
`|Δφ| ≥ 180°`, временном разрыве больше `3·median(dt)` или отсутствии
скорости.

Данные:

- 70 ударов;
- 67 скоростей взяты напрямую из `impacts.csv`;
- 2 — из `movie05/e_recalc_all`;
- 1 — экстраполяция по локальной параболе (`id=4`);
- все 70 точек имеют скорость и фазу;
- 7 сегментов, 6 разрывов по времени;
- диапазон `φ = 18.4…309.8°`, `v = −0.930…−0.086 м/с`.

Файлы:

- [`fig/video9_v_pre_vs_phase_polyline.svg`](./fig/video9_v_pre_vs_phase_polyline.svg);
- [`pic/video9_v_pre_vs_phase_polyline.png`](./pic/video9_v_pre_vs_phase_polyline.png);
- [`cad/video9_v_pre_vs_phase_polyline.csv`](./cad/video9_v_pre_vs_phase_polyline.csv);
- [`cad/video9_v_pre_vs_phase_polyline_summary.json`](./cad/video9_v_pre_vs_phase_polyline_summary.json).

### 4.11. video9: Poincaré section `(z,v)` при `φ=0`

Строится по `measurements.csv`:

```text
x = z_ball_bottom − z_table
y = v_ball − v_table
```

в моменты `φ = 0` (переход стола снизу вверх через среднее).
Результат: 298 переходов, **250 точек**, 48 пропущено из-за отсутствия
шарика в этот момент. Диапазоны:

```text
z_rel = −14.4…49.0 мм
v_rel = −0.868…1.027 м/с
```

Это **не одна неподвижная точка**, а широкое облако/ветви: video9 не
даёт чистой 1T-орбиты в сечении. Часть выбросов может быть ошибками
трекинга (шар ниже стола), поэтому сечение стоит читать как
диагностическую карту, а не как идеальный фазовый портрет.

### 4.12. video9: фазовые портреты стола и шарика

Окно `40…50 с`: 300 кадров, 5 ударов, 91 % валидных кадров шарика.

- слева — стол: `z_table` vs `v_table`, видны замкнутые петли;
- справа — шарик: `z_ball_bottom` vs `v_ball`, видны петли/переходы;
- удары отмечены красными крестиками.

Если `v_ball_real` в `measurements.csv` пустая, скорость
восстанавливалась SavGol-производной `z_ball_bottom` с пересчётом
`*16/dt`.

Файлы:

- [`fig/video9_poincare_zv_phi0.svg`](./fig/video9_poincare_zv_phi0.svg);
- [`pic/video9_poincare_zv_phi0.png`](./pic/video9_poincare_zv_phi0.png);
- [`cad/video9_poincare_zv_phi0.csv`](./cad/video9_poincare_zv_phi0.csv);
- [`cad/video9_poincare_zv_phi0_summary.json`](./cad/video9_poincare_zv_phi0_summary.json);
- [`fig/video9_phase_portrait_table_ball.svg`](./fig/video9_phase_portrait_table_ball.svg);
- [`pic/video9_phase_portrait_table_ball.png`](./pic/video9_phase_portrait_table_ball.png);
- [`cad/video9_phase_portrait_table_ball_summary.json`](./cad/video9_phase_portrait_table_ball_summary.json).

### 4.13. Poincaré section для video8 и video10

Аналогично video9: `(z_ball−z_table, v_ball−v_table)` при `φ=0`.

| Видео | Переходов | Точек | Пропущено | `z_rel`, мм | `v_rel`, м/с |
|---|---:|---:|---:|---|---|
| video8 | 223 | 223 | 0 | −9.55…26.87 | −0.593…0.948 |
| video10 | 132 | 131 | 1 | −4.73…26.81 | −0.634…1.005 |
| video9 (для сравнения) | 298 | 250 | 48 | −14.42…49.03 | −0.868…1.027 |

Визуально:

- **video10** даёт более структурированную полосу/ветвь, меньше «мусора»;
- **video8** — широкое облако с несколькими сгустками;
- **video9** — самое размазанное облако.

Это согласуется с режимной статистикой: video10 — лучший по числу
strict 1T, video8 — по длительности эпизодов, video9 — самый слабый.

Файлы:

- [`fig/poincare_zv_video8_video10.svg`](./fig/poincare_zv_video8_video10.svg);
- [`fig/video8_poincare_zv_phi0.svg`](./fig/video8_poincare_zv_phi0.svg),
  [`fig/video10_poincare_zv_phi0.svg`](./fig/video10_poincare_zv_phi0.svg);
- [`cad/video8_poincare_zv_phi0.csv`](./cad/video8_poincare_zv_phi0.csv),
  [`cad/video10_poincare_zv_phi0.csv`](./cad/video10_poincare_zv_phi0.csv);
- [`cad/video8_poincare_zv_phi0_summary.json`](./cad/video8_poincare_zv_phi0_summary.json),
  [`cad/video10_poincare_zv_phi0_summary.json`](./cad/video10_poincare_zv_phi0_summary.json).

### 4.14. Poincaré section для всех video1…video13

Общая сетка 4×4: `(z_ball−z_table, v_ball−v_table)` при `φ=0`.
Панели **отсортированы по средней реальной частоте** `f=16/T`;
в заголовке — `f_ср`.

| № | Видео | f_ср, Гц | Переходов | Точек | Пропущено |
|---:|---|---:|---:|---:|---:|
| 1 | video8 | 7.673 | 223 | 223 | 0 |
| 2 | video10 | 7.960 | 132 | 131 | 1 |
| 3 | video7 | 8.226 | 267 | 267 | 0 |
| 4 | video11 | 8.360 | 271 | 190 | 81 |
| 5 | video2 | 8.740 | 169 | 146 | 23 |
| 6 | video12 | 8.848 | 168 | 164 | 4 |
| 7 | video3 | 9.162 | 122 | 122 | 0 |
| 8 | video4 | 9.291 | 82 | 81 | 1 |
| 9 | video6 | 9.527 | 95 | 95 | 0 |
| 10 | video1 | 9.745 | 218 | 192 | 26 |
| 11 | video13 | 9.809 | 414 | 245 | 169 |
| 12 | video5 | 9.853 | 68 | 68 | 0 |
| 13 | video9 | 10.107 | 298 | 250 | 48 |

Видно, что форма сечения сильно зависит от видео: у `video7`, `video8`,
`video10` есть компактное ядро, у `video9` — широкое облако, у `video13`
— широкая ветвь. Это согласуется с тем, что 1T — не единственный режим.

Файлы:

- [`fig/poincare_zv_all_videos.svg`](./fig/poincare_zv_all_videos.svg);
- `fig/videoN_poincare_zv_phi0.svg` — по одному на видео;
- `cad/videoN_poincare_zv_phi0.csv` и `summary.json` — по одному на видео.

### 4.15. Impact map `v_before` от фазы для всех видео

Сетка 4×4: `x = phase_time_deg` — время-фаза, отсчёт от нуля,
диапазон `0…360°`. `y = v_ball_pre` (реальное время, м/с).
Панели **отсортированы по средней частоте** (возрастание), в заголовке —
`f_ср` и число ударов.

Данные:

- всего ударов: **1163**;
- построено: **1161** (2 без фазы);
- скорость: **1054** напрямую, **105** экстраполяция, **4** из
  `e_recalc_all`;
- пропусков скорости: 0;
- `v_before = −2.458…1.596 м/с`.

Красные крестики — экстраполированные скорости. Они нужны, потому что
в `impacts.csv` есть пустые `v_ball_pre`; часть таких точек может быть
менее надёжной. Если нужна более консервативная версия, можно оставить
только `direct + e_recalc`.

Файлы:

Тепловая карта по каждому видео (доля ударов в ячейке, %) и та же
сортировка по средней частоте:

| № | Видео | f_ср, Гц |
|---:|---|---:|
| 1 | video8 | 7.673 |
| 2 | video10 | 7.960 |
| 3 | video7 | 8.226 |
| 4 | video11 | 8.360 |
| 5 | video2 | 8.740 |
| 6 | video12 | 8.848 |
| 7 | video3 | 9.162 |
| 8 | video4 | 9.291 |
| 9 | video6 | 9.527 |
| 10 | video1 | 9.745 |
| 11 | video13 | 9.809 |
| 12 | video5 | 9.853 |
| 13 | video9 | 10.107 |

Файлы:

- [`fig/impact_map_v_before_phi_all_videos.svg`](./fig/impact_map_v_before_phi_all_videos.svg);
- [`pic/impact_map_v_before_phi_all_videos.png`](./pic/impact_map_v_before_phi_all_videos.png);
- [`fig/impact_map_heatmap_all.svg`](./fig/impact_map_heatmap_all.svg) —
  общая тепловая карта;
- [`fig/impact_map_heatmap_by_video_sorted.svg`](./fig/impact_map_heatmap_by_video_sorted.svg) —
  тепловые карты по видео, отсортированы по средней частоте;
- [`cad/impact_map_v_before_phi.csv`](./cad/impact_map_v_before_phi.csv);
- [`cad/impact_map_v_before_phi_summary.json`](./cad/impact_map_v_before_phi_summary.json);
- [`cad/impact_map_heatmap.csv`](./cad/impact_map_heatmap.csv);
- [`cad/impact_map_heatmap_by_video.csv`](./cad/impact_map_heatmap_by_video.csv);
- [`cad/impact_map_heatmap_by_video_summary.json`](./cad/impact_map_heatmap_by_video_summary.json).

### 4.16. Карта режимов `r_left × r_right` для всех видео

Для каждого видео: `x = Δt/T` до удара, `y = Δt/T` после удара.
Точки — внутренние удары, у которых есть оба интервала; цвет — локальная
плотность (KDE, нормировка внутри видео). Панели **отсортированы по
средней частоте**.

Порядок: `video8, video10, video7, video11, video2, video12, video3,
video4, video6, video1, video13, video5, video9`.

Что видно:

- у `video8`, `video10`, `video7` плотное ядро около `1–1`;
- у `video11`, `video12`, `video3` — более широкие ветви;
- у `video9` — разреженное облако и мало точек;
- `video6` — диагностическое, почти без структуры.

Файлы:

- [`fig/mode_map_all_videos_density.svg`](./fig/mode_map_all_videos_density.svg);
- [`pic/mode_map_all_videos_density.png`](./pic/mode_map_all_videos_density.png);
- [`cad/mode_map_all_videos_density_summary.json`](./cad/mode_map_all_videos_density_summary.json).

### 4.17. Тепловая карта режимов `r_left × r_right` по видео

Та же карта режимов, но в виде 2D-гистограммы. Каждая панель
**нормирована на число точек в своей выборке**:

```text
цвет = count(ячейка) / N(видео) · 100 %
```

Поэтому панели с разным числом ударов можно сравнивать по форме
распределения. Оси логарифмические, панели отсортированы по средней
частоте (тот же порядок: `video8, video10, …, video9`).

Файлы:

- [`fig/mode_map_all_videos_heatmap.svg`](./fig/mode_map_all_videos_heatmap.svg);
- [`pic/mode_map_all_videos_heatmap.png`](./pic/mode_map_all_videos_heatmap.png);
- [`cad/mode_map_all_videos_heatmap.csv`](./cad/mode_map_all_videos_heatmap.csv);
- [`cad/mode_map_all_videos_heatmap_summary.json`](./cad/mode_map_all_videos_heatmap_summary.json).

### 4.18. Тепловая карта только для видео со стабильной частотой

Критерий: коэффициент вариации локальной частоты внутри видео

```text
CV(f) = std(f) / mean(f) ≤ 7.5 %
```

Оставлены 5 видео:

| Видео | f_ср, Гц | CV | N |
|---|---:|---:|---:|
| video7 | 8.226 | 5.9 % | 167 |
| video2 | 8.740 | 7.1 % | 87 |
| video4 | 9.291 | 4.7 % | 51 |
| video13 | 9.809 | 5.9 % | 91 |
| video5 | 9.853 | 7.1 % | 30 |

Исключены: `video10, video12, video6, video1, video11, video3, video9,
video8` — у них CV выше 7.5 % (частота заметно дрейфовала).

Каждая панель по-прежнему нормирована на **своё N**; цвет — % ударов
в ячейке. Панели отсортированы по средней частоте.

Файлы:

- [`fig/mode_map_stable_freq_heatmap.svg`](./fig/mode_map_stable_freq_heatmap.svg);
- [`pic/mode_map_stable_freq_heatmap.png`](./pic/mode_map_stable_freq_heatmap.png);
- [`cad/mode_map_stable_freq_heatmap.csv`](./cad/mode_map_stable_freq_heatmap.csv);
- [`cad/mode_map_stable_freq_heatmap_summary.json`](./cad/mode_map_stable_freq_heatmap_summary.json).

### 4.19. Все видео рядом: стабильные полностью, отсеянные — по stable-участкам

Одна общая тепловая карта:

- видео с `CV(f) ≤ 7.5 %` — **все точки**;
- остальные — только удары внутри **stable-фрагментов**
  `movie05/frequency_fragments` (разброс частоты ≤5 %, длительность ≥20 с);
- каждая панель нормирована на своё `N`; сортировка — по средней частоте
  выбранных точек.

По просьбе исключены `video1`, `video6`, `video7`, `video12`.
Осталось **9 панелей**:

`video8, video10, video11, video2, video3, video4, video13, video5, video9`.

Файлы:

- [`fig/mode_map_stable_plus_segments_heatmap.svg`](./fig/mode_map_stable_plus_segments_heatmap.svg);
- [`pic/mode_map_stable_plus_segments_heatmap.png`](./pic/mode_map_stable_plus_segments_heatmap.png);
- [`cad/mode_map_stable_plus_segments_summary.json`](./cad/mode_map_stable_plus_segments_summary.json).

### 4.20. То же, но точками с окрасом по плотности

Для той же выборки (9 видео, `video1/6/7/12` исключены; стабильные —
полностью, отсеянные — только stable-участки) построена точечная карта:

- точки — удары;
- цвет — локальная KDE-плотность, **нормированная внутри панели**;
- оси логарифмические, `0.25…4`;
- панели отсортированы по средней частоте.

Файлы:

- [`fig/mode_map_stable_plus_segments_density.svg`](./fig/mode_map_stable_plus_segments_density.svg);
- [`pic/mode_map_stable_plus_segments_density.png`](./pic/mode_map_stable_plus_segments_density.png);
- [`cad/mode_map_stable_plus_segments_density_summary.json`](./cad/mode_map_stable_plus_segments_density_summary.json).

### 4.20.1. Та же карта, но цвет — хронология

Для той же выборки 9 видео построена версия, где цвет точки — не плотность,
а **нормированное время внутри панели**:

- `0` — первый выбранный удар в видео;
- `1` — последний;
- панели и фильтрация те же, что в density-версии;
- без KDE и сглаживания.

Файлы:

- [`fig/mode_map_stable_plus_segments_chronology.svg`](./fig/mode_map_stable_plus_segments_chronology.svg);
- [`pic/mode_map_stable_plus_segments_chronology.png`](./pic/mode_map_stable_plus_segments_chronology.png);
- [`cad/mode_map_stable_plus_segments_chronology_summary.json`](./cad/mode_map_stable_plus_segments_chronology_summary.json).

### 4.20.2. Бифуркационная диаграмма периода от Γ

Аналог measured bifurcation diagram из nldlab:

- X — `Γ = A_fixed·ω²/g`, `A_fixed = 5 мм` (половина полного хода);
- Y — период между ударами, реальное время `dt_right/16`;
- `used_main=1`;
- отброшены интервалы вне `0.1 ≤ Δt/T ≤ 4` и `Γ>4.5`;
- `video6` исключён.

Итог: **924 точки**, `Γ = 0.33…4.44`, период `0.016…0.619 с`.
Основная масса — период `0.05…0.25 с`; видны вертикальные ветви/полосы,
как в nldlab. Диаграмма качественно похожа на их measured bifurcation
diagram, но `Γ` у нас уже, а точки зашумлены.

Файлы:

- [`fig/bifurcation_periods.svg`](./fig/bifurcation_periods.svg);
- [`pic/bifurcation_periods.png`](./pic/bifurcation_periods.png);
- [`cad/bifurcation_periods.csv`](./cad/bifurcation_periods.csv);
- [`cad/bifurcation_periods_summary.json`](./cad/bifurcation_periods_summary.json).

### 4.20.3. Бифуркационная диаграмма только периодов от f

Второй вариант — без `Γ`, только периоды от частоты. Амплитуда
зафиксирована `A=5 мм`.

- X — `f = 16/T`, Гц;
- Y — период между ударами, реальное время `dt_right/16`;
- `used_main=1`;
- отброшены интервалы вне `0.1 ≤ Δt/T ≤ 4`;
- `video6` исключён.

Итог: **951 точка**, `f = 5.68…15.28 Гц`, период `0.016…0.619 с`.
Основная масса — `8…11 Гц`, период `0.05…0.25 с`.

Файлы:

- [`fig/bifurcation_periods_vs_f.svg`](./fig/bifurcation_periods_vs_f.svg);
- [`pic/bifurcation_periods_vs_f.png`](./pic/bifurcation_periods_vs_f.png);
- [`cad/bifurcation_periods_vs_f.csv`](./cad/bifurcation_periods_vs_f.csv);
- [`cad/bifurcation_periods_vs_f_summary.json`](./cad/bifurcation_periods_vs_f_summary.json).

### 4.20.4. Только строгий 1T (оба соседних интервала)

Отдельная диаграмма только для ударов с `one_t_strict_main=1`:
**оба** соседних интервала `|Δt/T−1|≤0.10`.

- X — `f = 16/T`, Гц;
- Y — период между ударами, реальное время;
- точек: **62**;
- `video6` исключён;
- `A=5 мм` фиксирована.

Файлы:

- [`fig/bifurcation_periods_vs_f_1t.svg`](./fig/bifurcation_periods_vs_f_1t.svg);
- [`pic/bifurcation_periods_vs_f_1t.png`](./pic/bifurcation_periods_vs_f_1t.png);
- [`cad/bifurcation_periods_vs_f_1t.csv`](./cad/bifurcation_periods_vs_f_1t.csv);
- [`cad/bifurcation_periods_vs_f_1t_summary.json`](./cad/bifurcation_periods_vs_f_1t_summary.json).

### 4.20.5. Линеаризация строгого 1T: period = 1/f

Для строгого 1T ожидается `period_real ≈ 1/f` — точки около `y=x`.

МНК по 62 точкам:

```text
period = 0.9838·(1/f) + 0.00134
r = 0.9341, R² = 0.8726, RMSE = 0.0058 с
медианное относительное отклонение = 3.8 %
```

То есть строгий 1T действительно почти точно следует `period = 1/f`:
наклон 0.984 вместо 1.0, intercept 1.3 мс.

Файлы:

- [`fig/bifurcation_periods_vs_f_1t_linear.svg`](./fig/bifurcation_periods_vs_f_1t_linear.svg);
- [`pic/bifurcation_periods_vs_f_1t_linear.png`](./pic/bifurcation_periods_vs_f_1t_linear.png);
- [`cad/bifurcation_periods_vs_f_1t_linear_summary.json`](./cad/bifurcation_periods_vs_f_1t_linear_summary.json).

### 4.20.6. Плотность 1T-ударов по частоте и интервал бифуркации

Считалась доля 1T-ударов среди всех ударов:

```text
P_1T(f) = N_1T(f) / N_all(f)
```

Основная кривая — `one_t_any_raw` (хотя бы один соседний интервал 1T).
Строгий `both` (оба соседа) слишком редкий: 62 удара из 1081, поэтому
его доля 5–7 % и не даёт устойчивой формы.

Результат:

| Величина | Значение |
|---|---:|
| плотность 1T при 8.5–9.0 Гц | **38.4 %** |
| плотность 1T при 10.0–10.5 Гц | **27.3 %** |
| логистическая `f50` | **9.90 Гц** |
| интервал перехода | **9.61…10.18 Гц** |
| ожидание `Γ=2` | **9.97 Гц** |

То есть плотность 1T резко падает в интервале **примерно 9.6–10.2 Гц**,
что совпадает с теоретическим `Γ = Aω²/g ≈ 2` при `A=5 мм`.

Файлы:

- [`fig/one_t_fraction_vs_f.svg`](./fig/one_t_fraction_vs_f.svg);
- [`pic/one_t_fraction_vs_f.png`](./pic/one_t_fraction_vs_f.png);
- [`cad/one_t_fraction_vs_f.csv`](./cad/one_t_fraction_vs_f.csv);
- [`cad/one_t_fraction_vs_f_summary.json`](./cad/one_t_fraction_vs_f_summary.json).

### 4.21. Period-doubling через средний период

В первой версии проверки ошибочно требовалось `r1≈1` и `r2≈1` для каждого
интервала. Это ловит только симметричный случай. Правильно разрешать
асимметрию `T−δ`, `T+δ` и смотреть средний период:

```text
r_avg = (dt1 + dt2) / (T1 + T2)
q — ближайшее из 0.5, 1, 2, 4
|r_avg − q| ≤ 0.10
r1, r2 ∈ [0.5q, 1.5q]
period2: |φ_{i+2}−φ_i| < 10° и |φ_{i+1}−φ_i| > 20°
```

То есть period-doubling может выглядеть как `r1=0.8`, `r2=1.2` при
`r_avg≈1`; старая проверка его пропускала.

Троек, прошедших по `r_avg` и диапазону: **214**.

| q | Всего троек | Period-2 (фаза) | Period-2 (фаза + скорость) |
|---:|---:|---:|---:|
| 0.5T | 27 | 6 | 0 |
| **1T** | **147** | **17** | **4** |
| 2T | 35 | 3 | 0 |
| 4T | 5 | 0 | 0 |
| **Σ** | **214** | **26** | **4** |

Period-2 по видео (q=0.5 / 1 / 2):

- `video8` — 3 / 4 / 0;
- `video2` — 0 / 3 / 0;
- `video3` — 0 / 3 / 0;
- `video4` — 0 / 2 / 0;
- `video1` — 0 / 2 / 0;
- `video10` — 0 / 2 / 0;
- `video9` — 0 / 1 / 1;
- `video12` — 1 / 0 / 1;
- `video13` — 1 / 0 / 1;
- `video6` — 1 / 0 / 0.

Скоростью подтверждаются только **4** кандидата при `q=1`
(`video1`, `video4`, `video8`, `video9`). Остальные требуют более
надёжных скоростей/длинных серий.

Вывод: **period-doubling существует, но остаётся редким**; старая оценка
`5` была нижней границей. Основная часть 1T-троек — не 2-цикл, а обычное
повторение фазы. Пятна `2T` на mode map по-прежнему означают в первую
очередь spacing через два периода, а не period-doubling.

### 4.21.1. Версия без отсева по q: все тройки

Отдельно построен вариант **без фильтра по q**, чтобы не терять данные:
все тройки `movie04` с конечными `t`, `T`, `phase_time` — **1135**.
`used_main=1` у всех трёх ударов — 1013 троек; остальные 122 включают
хотя бы один QC-исключённый удар, но фаза/период у них валидны.

- **phase candidate** (возврат фазы `<10°`, чередование `>20°`) — **81**;
- из них `near q` (0.5/1/2/4 с допуском) — **29**;
- на графике серым — все тройки, оранжевым — phase candidate,
  красным кольцом — near q.

Это и есть «все точки»: ничего не отсеяно по близости к 1T/2T.

Файлы:

- [`fig/period2_check.svg`](./fig/period2_check.svg);
- [`pic/period2_check.png`](./pic/period2_check.png);
- [`cad/period2_check_triples.csv`](./cad/period2_check_triples.csv);
- [`cad/period2_check_summary.json`](./cad/period2_check_summary.json);
- [`fig/period2_check_all_triples.svg`](./fig/period2_check_all_triples.svg);
- [`pic/period2_check_all_triples.png`](./pic/period2_check_all_triples.png);
- [`cad/period2_check_all_triples.csv`](./cad/period2_check_all_triples.csv);
- [`cad/period2_check_all_triples_summary.json`](./cad/period2_check_all_triples_summary.json).

### 4.22. Сдвиг фазы `φ(i+1)−φ(i)` от `r_avg`

Отдельный график по всем 1135 тройкам, без отсева по q:

- `x = r_avg`;
- `y = φ(i+1) − φ(i)`, знаковая разность в `[−180°, 180°]`;
- серые — все тройки;
- оранжевые — phase candidate;
- красное кольцо — candidate + near q.

Ключевые числа:

| Показатель | Значение |
|---|---:|
| `|Δφ| < 10°` | **10.3 %** |
| `|Δφ| > 20°` | **79.9 %** |
| `20° < |Δφ| < 160°` | **72.1 %** |
| Медиана `Δφ` | **+9.3°** |
| Q25…Q75 | −49.2…+72.9° |
| P5…P95 | −152.2…+151.9° |

Вывод: **промежуточный сдвиг фазы — это норма, а не исключение.**
Только около 10 % троек имеют почти одинаковую фазу; 72 % — это
промежуточные значения, не 0° и не ±180°. Поэтому «фаза совпала»
нельзя считать типичным случаем; большинство ударов идёт с заметным
сдвигом между соседними ударами.

Файлы:

- [`fig/phase_step_vs_ravg.svg`](./fig/phase_step_vs_ravg.svg);
- [`pic/phase_step_vs_ravg.png`](./pic/phase_step_vs_ravg.png);
- [`cad/phase_step_vs_ravg_summary.json`](./cad/phase_step_vs_ravg_summary.json).

### 4.23. Гистограмма `φ_i − φ_{i+1}` при `r_avg ≈ 1`

Отбор: `|r_avg − 1| ≤ 0.10` — окрестность удвоения среднего периода.
Знак: `Δφ = φ_i − φ_{i+1}`, диапазон `−180…180°`, бины по 10°.

| Показатель | Значение |
|---|---:|
| Троек | **186** |
| Phase candidates | 28 |
| Медиана | **−4.4°** |
| Q25…Q75 | −41.8…+33.7° |
| `|Δφ| < 10°` | **13.4 %** |
| `|Δφ| > 20°` | **69.4 %** |

Распределение широкое: даже при `r_avg≈1` только 13 % троек имеют
почти нулевой сдвиг фазы. Основная масса — промежуточные сдвиги
`±20…180°`. То есть **совпадение фазы через один удар — меньшинство**;
чаще состояние заметно меняется.

Файлы:

- [`fig/hist_dphi_ravg1.svg`](./fig/hist_dphi_ravg1.svg);
- [`pic/hist_dphi_ravg1.png`](./pic/hist_dphi_ravg1.png);
- [`cad/hist_dphi_ravg1.csv`](./cad/hist_dphi_ravg1.csv);
- [`cad/hist_dphi_ravg1_summary.json`](./cad/hist_dphi_ravg1_summary.json).

### 4.24. Тепловые карты с частотой по второй оси

Две панели, `f` по вертикали:

- **слева:** `r_avg` по горизонтали (log2), все 1135 троек;
- **справа:** `Δφ = φ_i − φ_{i+1}` по горизонтали, только `r_avg≈1`
  (186 троек).

Частота — средняя локальная `f_real` трёх ударов тройки.
Диапазон `f = 6…12 Гц`, бин `0.25 Гц`; вне диапазона: слева 30 троек,
справа 1.

Что видно:

- основная масса слева — `r_avg` около `1–2`, `f≈8–9.5 Гц`;
- при `r_avg≈1` справа фазовая разность распределена широко по
  `Δφ` и по частоте; нет одной узкой линии;
- есть вклад на разных `f`, то есть сдвиг фазы не привязан к одной
  частоте.

Файлы:

- [`fig/heatmap_ravg_dphi_freq.svg`](./fig/heatmap_ravg_dphi_freq.svg);
- [`pic/heatmap_ravg_dphi_freq.png`](./pic/heatmap_ravg_dphi_freq.png);
- [`cad/heatmap_ravg_dphi_freq.csv`](./cad/heatmap_ravg_dphi_freq.csv);
- [`cad/heatmap_ravg_dphi_freq_summary.json`](./cad/heatmap_ravg_dphi_freq_summary.json).

### 4.25. Отдельная гистограмма числа троек от `r_avg`

Ранее распределение `r_avg` было только нижней левой панелью
комбинированного рисунка `period2_check_all_triples`. Теперь оно
вынесено в **самостоятельный файл**:

- `x = log2(r_avg)`, бины по 0.25 декады (в 2^0.25 раз);
- **все 1135 троек**, без отсева по q;
- пунктиром отмечены `0.5T`, `1T`, `2T`, `4T`.

| Показатель | Значение |
|---|---:|
| Троек | **1135** |
| `r_avg` min…max | **0.188…19.918** |
| Медиана `r_avg` | **1.451** |

Медиана `r_avg ≈ 1.45` — то есть типичный интервал между ударами
составляет примерно полтора периода стола. Пик распределения лежит
между `1T` и `2T`, а не строго на `1T`.

Файлы:

- [`fig/hist_ravg_all_triples.svg`](./fig/hist_ravg_all_triples.svg);
- [`pic/hist_ravg_all_triples.png`](./pic/hist_ravg_all_triples.png);
- [`cad/hist_ravg_all_triples.csv`](./cad/hist_ravg_all_triples.csv);
- [`cad/hist_ravg_all_triples_summary.json`](./cad/hist_ravg_all_triples_summary.json).

### 4.26. Тепловая карта на эту гистограмму: `r_avg` × частота

Та же разбивка по `r_avg` (бины `0.25` в `log2`, как в
`hist_ravg_all_triples`), но вдоль второй оси отложена частота `f_real`
тройки (средняя по трём ударам), бины `0.25 Гц`, диапазон `6…12 Гц`.

- основная панель — 2D-гистограмма, цвет = число троек в ячейке;
- сверху — маргинальная сумма по частоте, то есть та же гистограмма
  числа троек от `r_avg`, но только для `f` в диапазоне (1105 из 1135;
  30 троек выше `12 Гц`);
- справа — распределение по частоте;
- пунктир — `0.5T`, `1T`, `2T`, `4T`.

| Показатель | Значение |
|---|---:|
| Троек всего | **1135** |
| В диапазоне `f=6…12 Гц` | **1105** |
| Вне диапазона | 30 |
| Самая заполненная ячейка | `r_avg≈1.09`, `f≈8.1 Гц`, **18** троек |
| Медиана `f` | **8.81 Гц** |

Что видно: плотное ядро — `r_avg ≈ 1…2` при `f ≈ 8…9.5 Гц`.
При увеличении `r_avg` заполнение расползается по частоте и по
`r_avg`; устойчивых «полос» на фиксированной частоте нет, то есть
`r_avg` слабо привязан к частоте стола.

Файлы:

- [`fig/heatmap_hist_ravg_freq.svg`](./fig/heatmap_hist_ravg_freq.svg);
- [`pic/heatmap_hist_ravg_freq.png`](./pic/heatmap_hist_ravg_freq.png);
- [`cad/heatmap_hist_ravg_freq.csv`](./cad/heatmap_hist_ravg_freq.csv);
- [`cad/heatmap_hist_ravg_freq_summary.json`](./cad/heatmap_hist_ravg_freq_summary.json).

## 5. Единый CSV

[`cad/all_points.csv`](./cad/all_points.csv) — единственный поточечный
мастер-файл: **1175 строк, 64 колонки**. В нём есть все удары, включая
исключённые, и все новые величины:

- идентификация: `point_id`, `source`, `video`, `impact_id`;
- высота: `z_table_mm`, `trend_mm`, `z_detr_mm`, `h_mm`;
- цикл: `T_video_s`, `f_real_hz`, `A_mm`, `A_fit_mm`, `A_med_video_mm`,
  `A_expected_mm`, `A_ratio_*`;
- фаза: `s_raw`, `s_used`, `cos_phi`, `phase_deg`, `phase_time_deg`,
  `dphase_deg`;
- 1T: `dt_left/right`, `T_left/right`, `ratio_left/right`,
  `is_1t_left/right`, `one_t_strict_raw/main`, `one_t_any_raw`,
  `one_t_published`, `one_t_main`;
- QC: `amp_hampel_flag`, `amp_flag`, `used_main`, `exclude_reason`,
  `qc_flags`.

Для всех графиков, МНК и heatmap используется только `used_main == 1`.
Отдельных per-video CSV и отдельного `one_t_intervals.csv` нет — всё
интервальное уже в мастер-файле.

## 6. Проверки

- Всего 1175 = 1163 + 12; `used_main + excluded = 1175`.
- У всех `used_main=1` заполнена `phase_deg`; `φ ∈ [0,360)`,
  `cos φ ∈ [−1,1]`.
- Ни одна `used_main=1` точка не имеет амплитудного порядкового флага.
- `one_t_strict_main ⊆ one_t_strict_raw`; `one_t_strict_main=62`.
- МНК: `n_fit + n_cos_negative = n_total` для all и 1T; линия не выходит
  за `x_min…x_max`; `R²=r²`.
- Heatmap: сумма counts равна числу точек в диапазоне; 1T ⊆ all.
- Сверка `φ_h` и `φ_t`: медиана 5.38°, p95 48.80°.
- Все SVG/PNG/CSV/JSON непустые.

## 7. Ограничения

1. `A=(max−min)/2` — локальная оценка; при негармоническом ходе она
   отличается от `A_fit`. Это осознанный выбор пользователя; `A_fit`
   оставлен для контроля.
2. Строгий 1T (оба соседа) даёт всего 62 точки из 1175; это следствие
   выбранного критерия. Для сравнения `one_t_any_raw=398`.
3. `movie02_exp` даёт только 12 опубликованных ударов; остальные 104 удара
   `movie02` в этот этап не включались.
4. `video6` — диагностическое: свободного полёта нет; его 0 1T не должен
   трактоваться как физический результат.
5. Hampel в 13 видео `movie04` не сделал замен: трек уже сглажен. Это
   отражено в `summary.json`; Hampel не «подогнан» под ожидаемый результат.
6. `A_expected` из `summary.json` не всегда совпадает с фактическим ходом;
   при расхождении больше 4× используется `A_med` с
   `A_expected_source=median_fallback`.
7. `phase_time_deg` — только диагностика; все основные результаты —
   по `phase_deg` (высотная фаза).
8. **Шарик во всех экспериментах резиновый** (уточнение пользователя).
   Если ТЗ требует стальной шарик, это несоответствие ТЗ и эксперимента;
   в данной работе материал не переключался. Для резинового шарика
   падение `e` с `v_rel` и разброс `e` физически ожидаемы.

## 8. Воспроизведение

```bash
cd stages/movie06
./cad/run.sh
```

Скрипт читает только `stages/movie04`, `stages/movie02` и
`stages/movie02_exp`, пишет только внутри `stages/movie06`.

## 9. Обзор литературы

Отдельный человекочитаемый обзор статей, объясняющих наши диаграммы:
[`LiteratureReview.md`](./LiteratureReview.md).

В нём:

- базовые работы по шарику на вибрирующем столе (Holmes, Bapat,
  Luo & Han, Everson);
- period-locking/chattering/chaos (Luck & Mehta, Tufillaro, Pieranski,
  Wiesenfeld);
- `e(v)` и резиновый шарик (Hunt & Crossley, Müller, King, Aryaei,
  Zhang & Vu-Quoc);
- инженерные источники по кулачку/пружинам (Norton, Harris & Piersol);
- карта «диаграмма → статьи → что читать»;
- предложения, что добавить в проект;
- выделенные фрагменты/тезисы для чтения.

## 10. Стоимость генерации

Данные из локальной базы OpenCode (`session_message`) на момент составления
отчёта; модель `deepseek-flash`, сессия
`ses_d997df706ffetUDFhz0dpZShG0`.

| Категория | Токены | Стоимость |
|---|---:|---:|
| Входящие мимо кэша | 2 158 762 | $0.3238 |
| Закешированные входящие | 352 764 800 | $1.0583 |
| Исходящие (включая reasoning) | 555 540 | $0.3333 |
| **Всего** | **355 479 102** | **$1.7154** |

Ставки: $0.15/млн входящих мимо кэша, $0.003/млн закешированных,
$0.60/млн исходящих. Точная сумма `cost` по сообщениям: **$1.7154**.
Файл [`cad/cost.json`](./cad/cost.json) содержит актуальные числа на
момент составления отчёта.
