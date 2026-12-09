# video13

Обработка `/home/ignat/projects/boomboom/measurement/video13.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 691.67 с,
  20008 кадров, 28.93 fps, k=16.0.
- Обработано кадров: 19120.
- Обработано: 20.0…681.0 с по исходному видео; кромка стола сглажена
  bandpass-фильтром.
- Калибровка: 20…35 с;
  валидация: 20…35 с;
  независимый активный образец: 30…45 с.
- Наклон кромки: **1.862°**
  (std 1.506°); валидных кадров кромки
  19699 / 19699.
- Шарик: полный диаметр **D=32 px** (медиана по 1629 кадрам, p25…p75
  30…34), **r=16 px**, **s=3.2 px/мм**. Трекер полного диска —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py), `U_MAX=220`
  (отверстие рамы `y≈380` исключено). Покрытие 0.719; пропуски — уборка
  шара/перекрытие и контакты; отверстие/трубка не отслеживаются.
- Физика: `k_traj=15.69` при `k=16`, `a_real=-10.20 м/с²` (1.04 g),
  93 удара, 284 полётных участка (RMS 0.253 мм), 1 серия 1T.
- e: сырая медиана 0.941 (33 валидных) завышена 15 значениями >1;
  физическое подмножество 0…1 — медиана **0.658** (18 ударов).
  Старый e=0.048 был артефактом трека на отверстии рамы.
- Активный участок 30…45 с: 5 ударов, e=0.426, `k_traj=15.01`.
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
  (30–45 с).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_end.png](./pic/track_end.png),
  [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
