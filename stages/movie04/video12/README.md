# video12

Обработка `/home/ignat/projects/boomboom/measurement/video12.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 329.04 с,
  9736 кадров, 29.59 fps, k=16.0.
- Обработано кадров: 8847.
- Обработано: 20.0…319.0 с по исходному видео; кромка стола сглажена
  bandpass-фильтром.
- Калибровка: 20…35 с;
  валидация: 20…35 с;
  независимый активный образец: 219…234 с.
- Наклон кромки: **0.285°**
  (std 0.723°); валидных кадров кромки
  9439 / 9439.
- Шарик: полный диаметр **D=36 px** (медиана по 703 кадрам, p25…p75
  35…37), **r=18 px**, **s=3.6 px/мм**. Трекер полного диска —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py); покрытие
  0.923 (absent 681, interp 144), p95 скачка 5 px.
- Физика: `k_traj=15.47` при `k=16`, `a_real=-10.49 м/с²` (1.07 g),
  e медиана 0.557 (49 валидных), 105 ударов, 118 полётных участков
  (RMS 0.345 мм). Серий 1T ≥3 нет (WARN); 19 интервалов в ±10 %,
  но без непрерывной цепочки.
- Активный участок 219…234 с: 8 ударов, e=0.462, `k_traj=14.78`.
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
  (219–234 с).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_end.png](./pic/track_end.png),
  [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
