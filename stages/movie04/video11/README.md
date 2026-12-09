# video11

Обработка `/home/ignat/projects/boomboom/measurement/video11.mp4` конвейером [movie03](../../movie03/README.md),
адаптированным для этапа [movie04](../README.md).

- Полное видео: 536.48 с,
  16072 кадров, 29.96 fps, k=16.0.
- Обработано кадров: 15158.
- Обработано: 20.0…526.0 с по исходному видео; кромка стола сглажена
  bandpass-фильтром.
- Калибровка: 20…35 с;
  валидация: 20…35 с;
  независимый активный образец: 60…75 с.
- Наклон кромки: **1.419°**
  (std 0.373°); валидных кадров кромки
  15758 / 15758.
- Шарик: полный диаметр **D=34 px** (тёмный прогон 33 по 481 кадру,
  внешний контур ~36.6 с ореолом), **r=17 px**, **s=3.4 px/мм**.
  Трекер полного диска — [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py);
  покрытие 0.776, провалы — уход шара из трубки/перекрытие, не подмена
  трубкой/рукой.
- Физика: `k_traj=15.74` при `k=16`, `a_real=-10.14 м/с²` (1.03 g),
  e медиана 0.339 (41 валидный), 89 ударов, 4 серии через 1T.
- Активный участок 60…75 с: 5 ударов, e=0.859, `k_traj=14.69`.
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
  (60–75 с).
- Кадры с трекингом: [pic/track_start.png](./pic/track_start.png),
  [pic/track_mid.png](./pic/track_mid.png), [pic/track_end.png](./pic/track_end.png),
  [pic/track_impact.png](./pic/track_impact.png),
  [pic/track_active_impact.png](./pic/track_active_impact.png).
