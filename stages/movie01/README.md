# Преобразование отснятого видео эксперимента в 3Д модель


- Возьми итоговую модель вибростола из ./stages/fix13/
- Изучи видео проведения эксперимента на вибростоле ./stages/movie01/movie01.mp4
- Обрати внимание, что шарик подскакивает внутри прозрачной трубки.

Строго для первых 5 секунд видео

- Разбей видео по кадрам
- Для каждого кадра построй 3D модель: вибростол + шарик + прозрачная трубка

Формат результата

- ./stages/movie01/cad/movie/frame0001.step .... /stages/movie01/cad/movie/frameN.step - 3Д модель, включая шарик и трубку по одной на каждый кадр

# Результаты этапа

- Отчёт: [Report.md](./Report.md)
- Вопросы и решения: [Interview.md](./Interview.md)
- Кадры видео: `pic/frames/f00001.png … f00150.png` (720×1280, 30 fps,
  первые 5 с; 1-й файл = кадр 0 видео)
- 3D-модели кадров: [`cad/movie/frame0001.step` … `frame0150.step`](./cad/movie/)
  — полная сборка fix13 + шарик Ø10 + трубка Ø14×75 + подвес
- Исходники: `cad/track_tm.py`, `track_table.py`, `build_timeline.py`,
  `movie_model.py`, `frames.py`, `stl_frame.py`, `render_movie.py`,
  `figures.py`, `postprocess.py`, `mass.py`, `verify.py`
- Кинематика: [`cad/timeline2.csv`](./cad/timeline2.csv) (150 строк),
  [`cad/kinematics.json`](./cad/kinematics.json), `cad/ball.csv`,
  `cad/table.csv`
- Проверки / массы: [`cad/checks.csv`](./cad/checks.csv) (150 кадров),
  [`cad/mass_movie.csv`](./cad/mass_movie.csv)
- Эскизы: [`fig/trajectory.svg`](./fig/trajectory.svg) — стол и шарик по
  кадрам, [`fig/tube_mount.svg`](./fig/tube_mount.svg) — трубка и
  подвес, [`fig/frames_strip.svg`](./fig/frames_strip.svg) — 6 кадров
- Рендеры: `pic/render_frame0001_*.png`, `pic/render_frame0120_*.png`
  (iso/front/side/closeup), контактный лист `pic/contact_sheet.png`,
  калибровка — `pic/calib/*.png`
- Спецификация параметров: [`params.csv`](./params.csv)

**Ключевые числа.** 150 кадров; шарик резиновый **Ø10** (масштаб
**4,0 px/мм**); трубка **Ø14×75**, низ на **14 мм** над выемкой,
неподвижна; ход стола по видео **24,6 мм** (передняя кромка, близко к
камере), в модели нормирован на **cam_10 — 10 мм**, фаза из видео,
угол кулачка считается по профилю; высота шарика над накладкой
**1,3…30,1 мм**; полностью в трубке **48** кадров
(ещё 19 — шарик пересекает плоскость нижнего торца); видео снято в
замедлении **≈12×**.

**Масса** сборки с трубкой и шариком — см. `cad/mass_movie.csv`
(без дрели).
