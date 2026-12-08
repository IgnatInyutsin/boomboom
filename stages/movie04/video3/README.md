# video3

Обработка `/home/ignat/projects/boomboom/measurement/video3.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 269.84 с, 6457 кадров,
  29.35 fps, k=16.
- Калибровка: 60…75 с;
  валидация: 20…35 с.
- Первые 15 с — подготовка сцены; активная часть эксперимента — примерно
  60…270 с (см. Report.md).
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.

## Быстрый просмотр

- Движение: [fig/positions.svg](./fig/positions.svg)
- Удары и e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
- Скорости/ускорения/фаза: [fig/velocity.svg](./fig/velocity.svg),
  [fig/acceleration.svg](./fig/acceleration.svg), [fig/phase.svg](./fig/phase.svg)
- Адекватность: [fig/adequacy_validate.svg](./fig/adequacy_validate.svg)
  (0–15 с, подготовка) и [fig/adequacy_active.svg](./fig/adequacy_active.svg)
  (активный участок).
- Тест наклона камеры (120…135 с): [tilt_test/Report.md](./tilt_test/Report.md),
  [pic/tilt_compare.png](./tilt_test/pic/tilt_compare.png),
  [pic/tilt_detect.png](./tilt_test/pic/tilt_detect.png).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
