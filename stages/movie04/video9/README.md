# video9

Обработка `/home/ignat/projects/boomboom/measurement/video9.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 518.09 с,
  15527 кадров, 29.97 fps, k=16.0.
- Обработано кадров: 14385.
- Обработано: 20.0…500.0 с по исходному видео; кромка стола сглажена
  bandpass-фильтром, чтобы убрать переключения между двумя краями.
- Калибровка: 20…35 с;
  валидация: 20…35 с;
  независимый активный образец: 180…195 с.
- Наклон кромки: **0.598°**
  (std 0.454°); валидных кадров кромки
  14985 / 14985.
- Шарик: полный диаметр **D=32 px** (медиана по 6197 кадрам свободного
  полёта), **r=16 px**, **s=3.2 px/мм**. Трекер полного диска —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py); покрытие
  0.799, провалы — только контакт/перекрытие (все короче 1.2 с).
- Физика: `k_traj=15.06` при `k=16`, `a_real=-11.08 м/с²` (1.13 g),
  e медиана 0.854 (19 валидных), 70 ударов, 4 серии через 1T.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.

## Быстрый просмотр

- Полный силуэт шарика на десяти временах:
  [pic/ball_diameter.png](./pic/ball_diameter.png).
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
  (180–195 с).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_end.png](./pic/track_end.png),
  [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
