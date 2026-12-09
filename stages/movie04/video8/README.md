# video8

Обработка `/home/ignat/projects/boomboom/measurement/video8.mp4` конвейером
[movie03](../../movie03/README.md), адаптированным для этапа
[movie04](../README.md).

- Полное видео: 485.56 с, 14240 кадров, 29.33 fps, k=16.
- Обработано: 20…480 с (13490 кадров); ректификация **1.1394°**
  (фиксированная).
- Кромка стола (ревизия 2026-12-09): полосы вне шара 100–290 и 420–620,
  полярность **+1** (тёмная полоса → светлая плита), y=620…760;
  робастная медиана + ворота ±12 px + синусоида 2.0 с + Hampel/SavGol.
  Период **2.012 с** (полный), 2.046 (validate), 1.910 (active);
  rel_diff 0.006/0.023/0.045 — не 0.375, кромка не на шаре.
- Шарик: полный диаметр **D=39 px**, **r=19.5**, **s=3.9 px/мм**
  ([cad/ball_diameter.json](./cad/ball_diameter.json)); трекер —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py) с prior
  `cad/prior_core.csv` (DP r=10).
- Полный прогон: покрытие **1.0** (26 interp), p95/max скачка
  **13.5/59 px**, **132 удара**, `e=0.405` (74), `k_traj=15.21`,
  `a_real=-10.86 м/с²` (1.11 g), 66 полётных фитов, 4 серии 1T.
  Полный `check_adequacy` — **FAIL** только по пункту «шарик выше
  платформы»: касание 3.38 с (в конце 472…479 с шар лежит/катится по
  столу); трек/кромка/физика OK, но полный статус честно **FAIL**.
- Валидация 20…35: 1 удар, e нет (WARN). Активный 100…115: 2 удара,
  e=1.104 (1), `k_traj=14.54`, 1.21 g (WARN по e/сериям).
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.

## Быстрый просмотр

- Кромка/период: [fig/tilt_track.svg](./fig/tilt_track.svg),
  [pic/tilt_full_compare.png](./pic/tilt_full_compare.png),
  [cad/edge_line.csv](./cad/edge_line.csv).
- Полный силуэт: [pic/ball_diameter.png](./pic/ball_diameter.png).
- Движение: [fig/positions.svg](./fig/positions.svg),
  [fig/positions_validate.svg](./fig/positions_validate.svg),
  [fig/positions_active.svg](./fig/positions_active.svg).
- Удары/e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
