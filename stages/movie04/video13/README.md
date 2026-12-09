# video13

Обработка `/home/ignat/projects/boomboom/measurement/video13.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 691.67 с,
  20008 кадров, 28.93 fps, k=16.0.
- Обработано кадров: 19120.
- Обработано: 20.0…681.0 с
  (измерения по исходному видео; кромка сглажена bandpass-фильтром).
- Калибровка: 20…35 с;
  валидация: 20…35 с;
  активный образец: 305…320 с.
- Наклон кромки: **1.862°**
  (std 1.506°); валидных кадров кромки
  19699 / 19699.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh` (с ректификацией) или `./run_unrectified.sh`.

## Быстрый просмотр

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
  (активный участок).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
