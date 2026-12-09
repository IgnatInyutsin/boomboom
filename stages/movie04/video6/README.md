# video6

Обработка `/home/ignat/projects/boomboom/measurement/video6.mp4` конвейером
[movie03](../../movie03/README.md), адаптированным для этапа
[movie04](../README.md). Pipeline собран из обновлённого
[video5](../video5/README.md).

- Полное видео: 165.85 с, 4583 кадра, 27.63 fps, k=16.
- Обработано: 0…160 с (4422 кадра), ректифицированный клип
  `cad/rectified.mp4`; наклон кромки **−1.473°** (std 0.702°),
  валидных кадров кромки 4559/4559.
- Шарик: полный диаметр **D≈24 px**, **r=12 px**, **s=2.4 px/мм**
  ([cad/ball_diameter.json](./cad/ball_diameter.json)).
- Полный трек: покрытие **0.995** (4399 видимых, 23 absent, 10 interp).
  Но **свободного полёта нет**: 0 участков >2.5 мм, шар удерживается
  в трубке/катится у стола; e/удары — только диагностика, `k_traj` N/A.
- Статус: **WARN** (не SKIPPED): полный трек и диаметр представлены;
  автоматический FAIL — из-за N/A физики.
- Доказательство: [pic/no_ball_evidence.png](./pic/no_ball_evidence.png),
  [pic/ball_diameter.png](./pic/ball_diameter.png).
- Результат: [Report.md](./Report.md), параметры: [params.csv](./params.csv),
  воспроизведение: `./run.sh`.
