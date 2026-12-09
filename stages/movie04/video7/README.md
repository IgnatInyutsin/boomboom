# video7

Обработка `/home/ignat/projects/boomboom/measurement/video7.mp4` конвейером
[movie03](../../movie03/README.md), адаптированным для этапа
[movie04](../README.md).

- Полное видео: 527.68 с, 15516 кадров, 29.40 fps, k=16.
- Обработано: 0…520 с (15290 кадров), ректифицированный клип
  `cad/rectified.mp4`; постоянный угол **0.967°**.
- Кромка стола: полосы **140–250** и **430–540** (вне шара/трубки),
  полярность **+1** (тёмная полоса → светлая доска), y=530…630;
  робастная медиана + временные ворота + Hampel/SavGol. Диапазон
  **542.2…614.5 px**, период **2.07/1.95 с** (стол 2.03 с),
  rel_diff **0.028** (было 0.82).
- Шарик: полный диаметр **D=36 px**, **r=18 px**, **s=3.6 px/мм**
  ([cad/ball_diameter.json](./cad/ball_diameter.json)). Трекер —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py) с prior
  `cad/prior_core.csv`; покрытие **0.992**, p95/max скачка 6/46 px,
  interp 62.
- Физика: `k=16`, `k_traj=14.09`, `a_real=-12.65 м/с²` (1.29 g),
  **174 удара**, `e=0.598` (84), 154 полёта RMS 0.614 мм, 4 серии 1T.
- Поздний рабочий участок 500…520 с: 3 удара, e=0.670,
  `k_traj=13.99`. Статус **WARN**: полный `check_adequacy` — FAIL
  только по «непрерывному касанию» 32.4 с (шар подолгу у стола);
  трек и физика OK.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.

## Быстрый просмотр

- Кромка/период: [fig/tilt_track.svg](./fig/tilt_track.svg),
  [pic/tilt_full_compare.png](./pic/tilt_full_compare.png),
  [cad/edge_line.csv](./cad/edge_line.csv).
- Полный силуэт: [pic/ball_diameter.png](./pic/ball_diameter.png).
- Движение: [fig/positions.svg](./fig/positions.svg)
- Удары и e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
- Адекватность: [fig/adequacy_validate.svg](./fig/adequacy_validate.svg),
  [fig/adequacy_active.svg](./fig/adequacy_active.svg).
