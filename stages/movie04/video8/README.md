# video8

Обработка `/home/ignat/projects/boomboom/measurement/video8.mp4` конвейером
[movie03](../../movie03/README.md), адаптированным для этапа
[movie04](../README.md).

- Полное видео: 485.56 с, 14240 кадров, 29.33 fps, k=16.
- Обработано: 20…480 с (13490 кадров); ректификация **1.139°**
  сохранена.
- Шарик: полный диаметр **D=39 px**, **r=19.5 px**, **s=3.9 px/мм**
  ([cad/ball_diameter.json](./cad/ball_diameter.json)). Трекер —
  [pipeline/track_ball_v6.py](./pipeline/track_ball_v6.py);
  `u_min=20`, `u_max=200`, `x_tol=15`.
- Полный прогон: покрытие **0.761** (10265 видимых, 3167 absent,
  479 interp = 3.55 %), p95/max скачка **7/34 px**, **135 ударов**,
  `e=0.325` (58), `k_traj=15.06` при `k=16`,
  `a_real=-11.07 м/с²` (1.13 g), 89 полётов RMS 0.509 мм.
  Полный `check_adequacy` — **OK** (прежний FAIL снят).
- Валидация 20…35 с: 2 удара, e нет (WARN). Активный 100…115 даёт
  e>1, поэтому выбран поздний устойчивый участок **440…455 с**:
  5 ударов, e=0.780 (3), `k_traj=15.13`, 1.12 g, покрытие 0.861.
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.

## Быстрый просмотр

- Полный силуэт: [pic/ball_diameter.png](./pic/ball_diameter.png).
- Наклон/ректификация: [fig/tilt_track.svg](./fig/tilt_track.svg),
  [pic/tilt_full_compare.png](./pic/tilt_full_compare.png).
- Движение: [fig/positions.svg](./fig/positions.svg)
- Удары/e: [fig/impacts.svg](./fig/impacts.svg), [fig/e_vs_impact.svg](./fig/e_vs_impact.svg)
- Адекватность: [fig/adequacy_validate.svg](./fig/adequacy_validate.svg),
  [fig/adequacy_active.svg](./fig/adequacy_active.svg).
