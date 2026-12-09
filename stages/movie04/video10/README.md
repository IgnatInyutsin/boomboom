# video10

Обработка `/home/ignat/projects/boomboom/measurement/video10.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 295.97 с,
  8871 кадров, 29.97 fps, k=16.0.
- Обработано кадров: 7972.
- Обработано: 20.0…286.0 с по исходному видео; кромка стола сглажена
  bandpass-фильтром.
- Калибровка: 20…35 с;
  валидация: 20…35 с;
  независимый активный образец: 240…255 с.
- Наклон кромки: **0.000°**
  (std 0.262°); валидных кадров кромки
  8572 / 8572.
- Шарик: полный диаметр **D=39 px** (медиана по 950 кадрам свободного
  полёта), **r=19.5 px**, **s=3.9 px/мм**. Трекер полного диска —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py); покрытие
  0.996 (35 `absent` — короткие контакты), p95 скачка 6 px.
- Физика: `k_traj=15.31` при `k=16`, `a_real=-10.71 м/с²` (1.09 g),
  e медиана 0.868 (51 валидный), 83 удара, 5 серий через 1T.
- Активный участок 240…255 с: 6 ударов, e=0.645, `k_traj=16.01`.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.

## Быстрый просмотр

- Полный силуэт шарика: [pic/ball_diameter.png](./pic/ball_diameter.png).
- Наклон и ректификация: [fig/tilt_track.svg](./fig/tilt_track.svg),
  [pic/tilt_full_compare.png](./pic/tilt_full_compare.png),
  [cad/edge_line.csv](./cad/edge_line.csv), [cad/tilt.json](./cad/tilt.json).
- Движение: [fig/positions.svg](./fig/positions.svg)
- Удары и e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
- Скорости/ускорения/фаза: [fig/velocity.svg](./fig/velocity.svg),
  [fig/acceleration.svg](./fig/acceleration.svg), [fig/phase.svg](./fig/phase.svg)
- Адекватность: [fig/adequacy_validate.svg](./fig/adequacy_validate.svg)
  (20–35 с, валидация)
  и [fig/adequacy_active.svg](./fig/adequacy_active.svg)
  (240–255 с).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_end.png](./pic/track_end.png),
  [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
