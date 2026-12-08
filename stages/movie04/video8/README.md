# video8

Обработка `measurement/video8.mp4` (720×1280, 29.33 fps, 485.56 с).

**Статус: FAIL/SKIPPED.** Полный трек 20…480 с даёт 229 ударов и
`e` 0.358 (37), но p95/max скачка 21/121 px, 12.2 % интерполяций,
а 15-секундные окна не дают валидного `e` (0.20g и 2.50g). Числа —
только диагностические.

- Отчёт: [Report.md](./Report.md), решения: [Interview.md](./Interview.md)
- Положения: [pic/positions.png](./pic/positions.png)
- Кадры: [pic/track_mid.png](./pic/track_mid.png),
  [pic/track_impact.png](./pic/track_impact.png)
- Кромка: [pic/tilt_full_compare.png](./pic/tilt_full_compare.png),
  [fig/tilt_track.svg](./fig/tilt_track.svg)
- Адекватность: [fig/adequacy.svg](./fig/adequacy.svg)
