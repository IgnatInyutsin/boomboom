# Фаза 1T-удара от частоты стола

Этап `movie05` строит точечный график:

- **ось X** — измеренная локальная частота стола `f = 16 / T`, Гц;
- **ось Y** — фаза удара, `0…360°` (`0°` — переход стола снизу вверх через
  среднее положение);
- точки — 1T-серии и отдельные удары внутри этих серий.

Аппроксимация, линии тренда, фиты и сглаживание **не используются** — только
исходные точки.

## Источники

| Источник | Что берётся | Точек-серий | Точек-ударов |
|---|---|---:|---:|
| [`stages/movie04`](../movie04/README.md), video1…video13 | `cad/series.csv`, `cad/series_impacts.csv`, `params.csv` | 33 | 107 |
| [`stages/movie02_exp`](../movie02_exp/README.md) | `cad/series.csv`, `cad/series_impacts.csv` | 3 | 12 |
| **Итого** | | **36** | **119** |

`movie03` проверен, но **не включён**: по критериям `movie02_exp`
(≥3 удара, `|dt/T−1| ≤ 0.10`, разброс фазы ≤20°) 1T-серий там нет. В V1
14 ударов и только два одиночных 1T-интервала, в V2 — 5 ударов и ни одного
1T-интервала. Подробности — [`cad/movie03_check.json`](./cad/movie03_check.json).

## Что считается точкой

1. **Серия** — одна точка: средняя круговая фаза серии и средняя локальная
   частота серии. Это 36 больших маркеров на верхней панели.
2. **Удар** — одна точка на каждый удар внутри выбранных 1T-серий; частота
   берётся у серии. Это 119 маленьких маркеров на нижней панели.

Пороги серий взяты из опубликованных результатов и **не пересчитывались**:

- `movie04` — `min_impacts=3`;
- `movie02_exp` — `min_impacts=4`.

## Свёрнутая фаза (отдельный график)

Дополнительно построен отдельный график, который не заменяет основной:

- **`0…90°`** — красные точки, фаза как есть;
- **`270…360°`** — синие точки, фаза отображается как `360 − φ`;
- **`90…270°`** — на график не наносятся.

Результат: **18 красных + 8 синих** серий; **55 красных + 27 синих**
ударов. Исключено по правилу `90…270°`: **10 серий / 37 ударов**.

Файлы:

- [`fig/phase_vs_freq_folded.svg`](./fig/phase_vs_freq_folded.svg) — две
  панели: серии и удары;
- [`fig/phase_vs_freq_folded_series.svg`](./fig/phase_vs_freq_folded_series.svg)
  — только серии;
- [`pic/phase_vs_freq_folded.png`](./pic/phase_vs_freq_folded.png) — превью;
- [`cad/phase_vs_freq_folded_series.csv`](./cad/phase_vs_freq_folded_series.csv),
  [`cad/phase_vs_freq_folded_impacts.csv`](./cad/phase_vs_freq_folded_impacts.csv)
  — точки с исходной и свёрнутой фазой;
- [`cad/folded_summary.json`](./cad/folded_summary.json) — правило и список
  исключённых серий.

## Линеаризованный масштаб

Ещё один отдельный график — чистая замена координат:

- **X:** `1/f²`, с²;
- **Y:** `cos φ`, где `φ` — исходная фаза `0…360°`;
- сверху — обычная частота `f`, Гц;
- справа — `φ (cos-эквивалент)`, °, диапазон `0…180°`.

Использованы **все точки**: **36 серий** и **119 ударов**, без фильтра
по `plotted`, без деления на `branch` и без отбрасывания `90…270°`.
Функция `cos φ` сама склеивает `φ` и `360−φ`: у зеркальных фаз один и
тот же `cos φ`, поэтому на графике они сливаются в одну точку.
Отрицательный `cos φ` — нормальный случай (движение платформы вниз).
Ни `g`, ни `A`, ни `e` в этом масштабе **не используются**;
теоретических линий и аппроксимации нет.

Файлы:

- [`fig/phase_vs_freq_linearized.svg`](./fig/phase_vs_freq_linearized.svg) —
  серии;
- [`fig/phase_vs_freq_linearized_impacts.svg`](./fig/phase_vs_freq_linearized_impacts.svg)
  — удары;
- [`pic/phase_vs_freq_linearized.png`](./pic/phase_vs_freq_linearized.png) —
  превью;
- [`cad/phase_vs_freq_linearized_series.csv`](./cad/phase_vs_freq_linearized_series.csv),
  [`cad/phase_vs_freq_linearized_impacts.csv`](./cad/phase_vs_freq_linearized_impacts.csv)
  — `inv_f2` и `cos_phase`;
- [`cad/linearized_summary.json`](./cad/linearized_summary.json) — сводка.

## Фильтр по скорости платформы

Отдельный график, где точки отсеиваются не по фазовому окну `90…270°`,
а по знаку скорости платформы в момент удара:

- оставляем удар только при `v_table > 0` (стол движется вверх);
- серия остаётся, только если **все** её удары проходят этот признак;
- если хотя бы один удар серии не проходит — серия и её точки-удары
  выбрасываются.

Осталось **26 серий** из 36 и **83 удара** из 119. Исключено **10 серий**:
`video6` S1, `video7` S2, `video8` S1/S2, `video9` S1…S4,
`video11` S1/S4.

Фаза остаётся исходной: `x = 1/f²`, `y = cos φ`. Поэтому
`video1` S2 с фазой `103.2°`, прошедшая по `v_table`, остаётся и даёт
`cos φ < 0` — на графике она зелёная.

Файлы:

- [`fig/phase_vs_freq_velocity_filtered.svg`](./fig/phase_vs_freq_velocity_filtered.svg)
  — серии;
- [`fig/phase_vs_freq_velocity_filtered_impacts.svg`](./fig/phase_vs_freq_velocity_filtered_impacts.svg)
  — удары;
- [`pic/phase_vs_freq_velocity_filtered.png`](./pic/phase_vs_freq_velocity_filtered.png)
  — превью;
- [`cad/phase_vs_freq_velocity_series.csv`](./cad/phase_vs_freq_velocity_series.csv),
  [`cad/phase_vs_freq_velocity_impacts.csv`](./cad/phase_vs_freq_velocity_impacts.csv)
  — точки с `v_table` и флагом фильтра;
- [`cad/velocity_filter_summary.json`](./cad/velocity_filter_summary.json) —
  счётчики и список исключённых серий.

## Независимый пересчёт `e`

В [`e_recalc_all/`](./e_recalc_all/Report.md) лежит отдельный пересчёт `e`
по всем `video1…video13` без использования сохранённых в проекте значений:

- метод: свободный полёт `gap > 2 мм`, время полёта до/после ≥ 0.35 с,
  параболический фит `RMS ≤ 1.0 мм`, контактный разрыв ≤ 0.30 с;
- всего валидных событий: **125**;
- среднее `e = 0.5363`, выборочная дисперсия `0.1370`, медиана `0.4317`;
- физическое подмножество `0 ≤ e ≤ 1`: **109** событий, среднее `0.4215`,
  выборочная дисперсия `0.0384`;
- `video6` — 0 валидных ударов; `video5` — всего 1.

Подробности, разбивка по видео и выбросы:
[`e_recalc_all/Report.md`](./e_recalc_all/Report.md).

## `e` от относительной скорости

Отдельный график по независимому пересчёту:

- **X:** относительная скорость сближения `v_table − v_ball_pre` в реальном
  времени, м/с (`k=16`);
- **Y:** `e`;
- только события с `e < 1`; события `e ≥ 1` не нанесены;
- точки окрашены по видео.

Осталось **109 точек**, исключено **16** событий с `e ≥ 1`.
Диапазон скорости: **0.592…1.331 м/с**, `e`: **0.009…0.949**.

МНК-прямая: `e = −0.628·v + 1.011`; коэффициент корреляции Пирсона
`r = −0.507`, `R² = 0.257`.

Файлы:

- [`fig/e_vs_approach.svg`](./fig/e_vs_approach.svg);
- [`pic/e_vs_approach.png`](./pic/e_vs_approach.png);
- [`cad/e_vs_approach.csv`](./cad/e_vs_approach.csv);
- [`cad/e_vs_approach_summary.json`](./cad/e_vs_approach_summary.json).

## Фрагменты по частоте стола

Отдельный анализ в [`frequency_fragments/`](./frequency_fragments/README.md):
видео `movie04` делятся на участки с малой вариацией частоты стола, для
каждого участка считается круговая медиана фазы удара.

- блоки частоты — по 10 с видео, границы на переходах стола;
- единый порог смены режима — **5 %** по частоте;
- фрагмент — **≥ 20 с**;
- основные точки — **≥ 10 ударов**, полые — 5…9;
- `video6` исключён.

Результат: **36** основных фрагментов (676 ударов), **25** полых и **23**
фрагмента с < 5 ударами (только в CSV). Медиана длительности основного
фрагмента — **45.7 с**.

- [`fig/phase_median_vs_freq.svg`](./frequency_fragments/fig/phase_median_vs_freq.svg) —
  медиана фазы от реальной частоты;
- [`pic/phase_median_vs_freq.png`](./frequency_fragments/pic/phase_median_vs_freq.png) —
  превью;
- [`cad/fragments.csv`](./frequency_fragments/cad/fragments.csv) — все фрагменты;
- [`frequency_fragments/Report.md`](./frequency_fragments/Report.md) — отчёт.

## Фаза и косинус фазы от номера удара

По каждому видео строятся **два отдельных графика** — `cos φ` и `φ` от
**номера удара** (id из `impacts.csv`). Наложенных overlay-графиков нет.
Дополнительно есть **одна общая картинка-grid**: сетка small multiples
`4×4`, по панели на видео (последняя ячейка пустая), — это не наложение
всех видео на одни оси.

- **Почему `cos φ`.** Фаза `φ` и `360−φ` физически дают одно и то же
  положение платформы, поэтому `cos φ` склеивает их в одну точку и убирает
  искусственный разрыв на `0°/360°`. На графике `cos φ` горизонтали
  `0`, `+1`, `−1`.
- **График фазы.** `X = impact_id`, `Y = φ` в `0…360°`, только удары
  своего видео; точки и тонкая линия между последовательными ударами;
  горизонтали `0°` и `360°` (одна и та же фаза), сетка. В заголовке —
  видео, медианная реальная частота стола `f_real = 16/T` и число точек.
  `video6` — пунктир, маркер `×` и подпись «диагностическое».
- **Фаза пересчитана по `table.csv`**, а не взята из impact-строк
  `measurements.csv`: там найден баг интерполяции через `360→0`
  (34 удара около `0°` испорчены). Пересчёт повторяет
  [`frequency_fragments/cad/build_fragments.py`](./frequency_fragments/cad/build_fragments.py):
  `y` сглаживается Hampel(`k=2`), `z = −(y − mean(y))`, ищутся переходы
  `z` снизу вверх `C[k]`, затем
  `φ = 360°·(t − C[k]) / (C[k+1] − C[k])` при `C[k] ≤ t < C[k+1]`.
- **Пропуски.** Если удар не охвачен двумя соседними переходами, он не
  наносится, а причина пишется в CSV: `before first upward crossing` или
  `after last upward crossing`.
- **`video6` — диагностическое**: свободного полёта нет; графики
  помечены оранжевым цветом.

Итог: 1163 удара, 1155 точек с фазой, 8 пропущено; `φ` в
`0.294668…359.920224°`, `cos φ` в `−1.000000…0.999999`, `cos φ < 0`
у 459 точек, около `0°/360°` (`φ < 10°` или `φ ≥ 350°`) — 104 точки.
Графиков: 13 `cos φ` + 13 `φ` + 1 общий grid = 27.

- [`fig/cos_phase_vs_impact_videoN.svg`](./fig/cos_phase_vs_impact_video1.svg),
  [`pic/cos_phase_vs_impact_videoN.png`](./pic/cos_phase_vs_impact_video1.png) —
  13 графиков `cos φ`;
- [`fig/phase_vs_impact_videoN.svg`](./fig/phase_vs_impact_video1.svg),
  [`pic/phase_vs_impact_videoN.png`](./pic/phase_vs_impact_video1.png) —
  13 графиков фазы `φ` с частотой и числом точек в заголовке;
- [`fig/phase_vs_impact_grid.svg`](./fig/phase_vs_impact_grid.svg),
  [`pic/phase_vs_impact_grid.png`](./pic/phase_vs_impact_grid.png) —
  общий grid `4×4` из 13 панелей фазы (общие подписи осей, `n` и
  `f_real` в заголовке каждой панели);
- [`cad/cos_phase_vs_impact.csv`](./cad/cos_phase_vs_impact.csv) — все точки
  (`video, impact_id, t_video, phase_deg, cos_phase, used, reason`);
- [`cad/cos_phase_vs_impact_summary.json`](./cad/cos_phase_vs_impact_summary.json) —
  счётчики по видео, общие и медианные частоты.

## Пометки качества

- `video6` — диагностика: свободного полёта нет, серия формальная; на графике
  перечёркнутый маркер.
- `video2`, `video6`, `video7`, `video8` — полный `FAIL` проверки
  адекватности; на графике обведены чёрным. У `video2` FAIL относится к
  подготовке 0…40 с, у `video7`/`video8` — к длительному касанию; сами
  1T-серии при этом сохранены.
- `video10` — единственное видео с полным `OK`.
- `video12` — 0 серий 1T, точки нет.

## Файлы

- [`cad/plot_phase_vs_freq.py`](./cad/plot_phase_vs_freq.py) — сбор данных,
  CSV, SVG/PNG и проверки.
- [`cad/plot_phase_vs_freq_folded.py`](./cad/plot_phase_vs_freq_folded.py) —
  свёрнутая фаза `0…90°` / `270…360°` и отдельный график.
- [`cad/plot_phase_vs_freq_linearized.py`](./cad/plot_phase_vs_freq_linearized.py)
  — все точки, `cos φ` от `1/f²`, без фильтра и без `g/A/e`;
  `φ` и `360−φ` дают один `cos φ`.
- [`cad/filter_velocity_and_plot.py`](./cad/filter_velocity_and_plot.py) —
  фильтр `v_table > 0` и графики по нему.
- [`cad/plot_cos_phase_vs_impact.py`](./cad/plot_cos_phase_vs_impact.py) —
  `cos φ` от номера удара по видео, пересчёт фазы по `table.csv`.
- [`cad/plot_phase_vs_impact.py`](./cad/plot_phase_vs_impact.py) —
  отдельные графики фазы `φ` `0…360°` по видео с частотой в заголовке.
- `fig/cos_phase_vs_impact_videoN.svg` и
  `fig/phase_vs_impact_videoN.svg` — по графику на каждое видео
  (13 `cos φ` + 13 `φ`);
  [`fig/phase_vs_impact_grid.svg`](./fig/phase_vs_impact_grid.svg) —
  общий grid `4×4` из 13 панелей фазы.
- [`cad/phase_vs_freq_series.csv`](./cad/phase_vs_freq_series.csv) — 36 точек
  уровня серии.
- [`cad/phase_vs_freq_impacts.csv`](./cad/phase_vs_freq_impacts.csv) — 119
  точек уровня удара.
- [`cad/phase_vs_freq.csv`](./cad/phase_vs_freq.csv) — длинная таблица оба
  уровня.
- [`cad/summary.json`](./cad/summary.json) — счётчики, диапазоны, проверки.
- [`cad/movie03_check.json`](./cad/movie03_check.json) — почему `movie03`
  не включён.
- [`fig/phase_vs_freq.svg`](./fig/phase_vs_freq.svg) — основной график:
  сверху серии, снизу удары.
- [`fig/phase_vs_freq_series.svg`](./fig/phase_vs_freq_series.svg) — только
  серии.
- [`fig/phase_vs_freq_impacts.svg`](./fig/phase_vs_freq_impacts.svg) — только
  удары.
- [`pic/phase_vs_freq.png`](./pic/phase_vs_freq.png) — растровое превью.
- [`Report.md`](./Report.md) — итоги и стоимость.
- [`Interview.md`](./Interview.md) — вопросы и решения.

## Запуск

```bash
cd stages/movie05
./cad/run.sh
```

Скрипт только читает `movie04`, `movie02_exp` и `movie03`, а пишет только
внутри `stages/movie05`.
