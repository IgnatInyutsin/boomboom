# video5

Обработка `/home/ignat/projects/boomboom/measurement/video5.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 115.19 с,
  3312 кадров, 28.75 fps, k=12.7.
- Обработано кадров: 3163.
- Обработано: 0.0…110.0 с
  (ректифицированный клип `cad/rectified.mp4`, генерируется `run.sh`).
- Калибровка: 20…35 с;
  валидация: 45…60 с;
  активный образец: 60…75 с.
- Наклон кромки: **2.170°**
  (std 0.590°); валидных кадров кромки
  3163 / 3163.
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
  (45–60 с, валидация)
  и [fig/adequacy_active.svg](./fig/adequacy_active.svg)
  (активный участок).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
