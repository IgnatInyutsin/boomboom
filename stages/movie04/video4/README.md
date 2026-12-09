# video4

Обработка `/home/ignat/projects/boomboom/measurement/video4.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 265.04 с,
  7688 кадров, 29.01 fps, k=16.0.
- Обработано кадров: 4061.
- Обработано: 120.0…260.0 с
  (ректифицированный клип `cad/rectified.mp4`, генерируется `run.sh`).
- Калибровка: 30…45 с;
  валидация: 120…135 с;
  активный образец: 120…135 с.
- Наклон кромки: **2.339°**
  (std 0.317°); валидных кадров кромки
  7542 / 7542. Ректификация сохранена (`cad/rectified.mp4`).
- Шарик: полный диаметр **D=40 px**, **r=20 px**, **s=4.0 px/мм**
  (радиальный градиентный круг R=20.1 px; `cad/ball_diameter.json`).
  Трекер — [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py),
  покрытие 0.900.
- Физика: `k=16`, `k_traj=15.76`, `a_real=-10.12 м/с²` (1.03 g),
  54 удара, `e=0.905` (24; физическое подмножество 0…1 — 0.669),
  3 серии 1T.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh` (с ректификацией).

## Быстрый просмотр

- Полный силуэт: [pic/ball_diameter.png](./pic/ball_diameter.png).
- Наклон и ректификация: [fig/tilt_track.svg](./fig/tilt_track.svg),
  [pic/tilt_full_compare.png](./pic/tilt_full_compare.png),
  [cad/edge_line.csv](./cad/edge_line.csv), [cad/tilt.json](./cad/tilt.json).
- Движение: [fig/positions.svg](./fig/positions.svg)
- Удары и e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
- Скорости/ускорения/фаза: [fig/velocity.svg](./fig/velocity.svg),
  [fig/acceleration.svg](./fig/acceleration.svg), [fig/phase.svg](./fig/phase.svg)
- Адекватность: [fig/adequacy_validate.svg](./fig/adequacy_validate.svg)
  (120–135 с, валидация)
  и [fig/adequacy_active.svg](./fig/adequacy_active.svg)
  (активный участок).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
