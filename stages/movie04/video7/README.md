# video7

Обработка `measurement/video7.mp4` (720×1280, 29.40 fps, 527.68 с).

**Статус: SKIPPED.** Человек удерживает трубку с шариком; устойчивых
свободных полётов и ударов о плиту нет. Автокалибровка даёт кромку
y≈581.4 px, период 2.030 с, когерентность 0.67; проба в пяти окнах
показывает медленный дрейф шара/трубки (y≈475…513, x 335→356) без
периодических отскоков.

- Диагностика: [Report.md](./Report.md), [Interview.md](./Interview.md)
- Автокалибровка: [cad/autocalib_20_35.json](./cad/autocalib_20_35.json)
- Проба: [cad/probe/](./cad/probe/)
- График: [fig/ball_probe.svg](./fig/ball_probe.svg)
- Кадры: [pic/attempt_60.png](./pic/attempt_60.png),
  [pic/attempt_240.png](./pic/attempt_240.png),
  [pic/attempt_480.png](./pic/attempt_480.png)

Полный пайплайн не запускался; `e`, `k_traj` и серии не публикуются.
