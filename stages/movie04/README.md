# Обработка серии видео эксперимента

Этап `movie04` переносит готовый конвейер [movie03](../movie03/README.md) на
новые видео: для каждого файла создаётся папка с именем файла (basename mp4),
внутри — полная обработка, графики и проверки. Задача этапа —
[PROMPT.md](./PROMPT.md).

## Что делает этап

1. **Автокалибровка** сцены по короткому окну (по умолчанию 15 с; для
   `video1` — 60…75 с): кромка стола, период, коридор шарика, масштаб по
   шарику Ø10 мм.
2. **Валидация** 15-секундного окна: трекинг, удары, `e`, серии, проверка
   адекватности. При `FAIL` полный прогон останавливается — трекинг нужно
   поправить (кандидат коридора, пороги) до обработки всего файла.
3. **Полный прогон**: координаты, скорости, ускорения, фаза, удары с
   субкадровым временем, `e`, серии ударов через период стола (movie02_exp).
4. **Отчёты**: `Report.md`, `README.md`, `params.csv` в папке видео.

Адекватность проверяется методами ранних итераций
([movie02](../movie02/Report.md),
[movie02_exp](../movie02_exp/README.md),
[movie03](../movie03/Report.md)): параболичность полёта, ускорение vs
`g/k²`, непрерывность трека, замыкание зазора в ударах, частота стола,
`e`, серии через 1T. Эталоны — [`cad/baseline.json`](./cad/baseline.json).

## Структура

```
stages/movie04/
├── PROMPT.md  README.md  Interview.md  Report.md
├── cad/                     общий код для всех видео
│   ├── common.py … figures.py   копия movie03 (минимальные правки)
│   ├── prepare_run.py       калибровка → окна валидации и трекинга
│   ├── figures_extra.py     скорости, ускорения, фаза, e
│   ├── series_check.py      серии через период стола (movie02_exp)
│   ├── check_adequacy.py    PASS/WARN/FAIL + adequacy.svg
│   ├── interval_summary.py  сводка по активной части файла
│   ├── tilt.py              первая версия оценки угла (тест 15 с)
│   ├── edge_line.py         кромка одной линией + пофреймовая ректификация
│   ├── make_report.py       Report.md, README.md, params.csv
│   ├── new_video.py         создание папки видео
│   ├── run_video.py         прогон одного видео (без ректификации)
│   ├── run_tilted.py        прогон с ректификацией наклона
│   └── run_all.sh           прогон всех видео этапа
└── <имя_видео>/
    ├── config.json  run.sh  README.md  Report.md  Interview.md  params.csv
    ├── cad/         calib.json, table.csv, ball.csv, measurements.csv,
    │                impacts.csv, e_vs_impact.csv, summary.json,
    │                analysis.json, adequacy.json, series*.csv,
    │                validate/…, active/… (характерные окна)
    ├── fig/         SVG-графики (полные, *_validate, *_active)
    └── pic/         PNG-кадры с трекингом и превью графиков
```

## Быстрый старт для нового видео

```bash
cd stages/movie04
python3 cad/new_video.py --video ../../measurement/VID_YYYYMMDD_HHMMSS.mp4
./cad/run_all.sh                    # или: <имя>/run.sh
```

Ручной выбор кандидата коридора (если авто-выбор ошибочен):

1. посмотреть `fig/candidates_validate.svg`;
2. задать `select` в `<имя>/config.json`;
3. повторить: `python3 cad/run_video.py <имя> --only select,validate,full,reports`.

Отдельные шаги: `--only calib,candidates,select,validate,full,reports`,
`--skip-validate`, `--allow-fail`, `--force-report`.

## Ручная адаптация под сцену

Если сцена отличается от тестов movie03 (другой край стола, ручная трубка,
камера с рук), параметры задаются в `<имя>/config.json`:

```json
"calib": {
  "t0": 60, "t1": 75,
  "edge_y": [600, 730],
  "overrides": {
    "table_edge_y": 615, "table_polarity": 1,
    "ball_x": 330, "ball_r_px": 10, "s_px_per_mm": 2.0,
    "table_period_s": 1.7456, "table_freq_hz": 0.5729,
    "table_y_min": 560, "table_y_max": 760
  }
},
"validate": {"t0": 0, "t1": 15},
"track": {"u_max": 180, "x_tol": 60},
"samples": [{"name": "active", "t0": 120, "t1": 135}],
"active_interval": [60, 349]
```

`calib.overrides` — ручное уточнение автокалибровки; `validate` — окно
проверки; `samples` — характерные 15-секундные окна (физика); `active_interval` —
интервал активной части для сводки. Порог серии задаётся блоком `series`:
`{"min_impacts": 3, "period_tol": 0.10, "phase_tol": 20.0, "near_phase_max": 25.0}`.

## Результаты

- [Report.md](./Report.md) — итоги этапа и стоимость генерации.
- [Interview.md](./Interview.md) — вопросы и принятые решения.
- Видео [`video1/`](./video1/README.md) — `measurement/video1.mp4`:
  10471 кадр, 349 с; активная часть 60…349 с; 95 ударов, `e` медиана 0.61,
  `k_traj` 13.93, RMS полёта 0.40 мм, стол 9.6 Гц; серии 1T при пороге
  ≥3 удара: **2** (#45–#47, #20–#22).
- Видео [`video2/`](./video2/README.md) — `measurement/video2.mp4`:
  8671 кадр, 297 с; активная часть 40…280 с; 89 ударов, `e` медиана 0.55,
  `k_traj` 14.18, RMS полёта 0.66 мм, стол 8.6 Гц; серии 1T при пороге
  ≥3 удара: **3** (#27–#29, #33–#35, #38–#40).
- Видео [`video3/`](./video3/README.md) — `measurement/video3.mp4`:
  7920 кадров, 269.84 с; рабочий интервал 20…240 с. Наклон кромки
  **5.458°** (std 0.787°), кромка **7044/7044** кадров, 0 провалов;
  после ректификации: **89 ударов**, `e` медиана 0.670 (40), `k_traj`
  14.80, **1.17g**, RMS полёта 0.61 мм, стол 9.07 Гц; серии 1T при пороге
  ≥3: **1** (#53–#55). Старый прогон без ректификации — в
  [`video3/cad/archive/unrectified/`](./video3/cad/archive/unrectified/);
  тест наклона 120…135 с — в
  [`video3/tilt_test/Report.md`](./video3/tilt_test/Report.md).
- Видео [`video4/`](./video4/README.md) — `measurement/video4.mp4`:
  7688 кадров, 265.04 с; рабочий интервал **120…260 с** (первые ~120 с —
  подготовка). Наклон кромки **2.339°**; после ректификации: **67 ударов**,
  `e` медиана 0.847 (24), `k_traj` 12.27, **1.07g**, RMS 0.79 мм, стол
  1.758 с (7.22 Гц); серии 1T min=3: **3**, min=4: **1**. Принято
  `k=12.7` по свободному полёту (при k=16 было 1.70g); итог адекватности
  полного прогона — **OK**. Снимок пайплайна: [`video4/FROZEN.md`](./video4/FROZEN.md).
- Видео [`video5/`](./video5/README.md) — `measurement/video5.mp4`:
  3312 кадров, 115.19 с; рабочий интервал **0…110 с**. Наклон кромки
  **2.170°**; после ректификации: **48 ударов**, `e` медиана 0.266 (11),
  `k_traj` 12.74, **1.0g**, RMS 0.92 мм, стол 1.669 с (7.61 Гц);
  серии 1T min=3: **0**, min=4: **0**. Итог — **WARN**: трек и физика
  полного прогона сходятся, но `e` валиден только у 11/48, а первые
  15 с — низкоэнергетичный старт (0.38g, сохранён в archive).
  Снимок пайплайна: [`video5/FROZEN.md`](./video5/FROZEN.md).
- Видео [`video6/`](./video6/README.md) — `measurement/video6.mp4`:
  4583 кадра, 165.85 с; **SKIPPED**. Человек удерживает трубку с шаром,
  устойчивых отскоков нет; автокалибровка даёт кромку y≈604.5 px, но
  когерентность периода 0.47. Проба трека — медленный дрейф без ударов;
  `e`/серии не публикуются. Диагностика: [`video6/Report.md`](./video6/Report.md).
