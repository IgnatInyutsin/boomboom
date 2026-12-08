#!/usr/bin/env python3
"""Создание папки нового видео в stages/movie04.

Имя папки — basename mp4 без расширения (соглашение этапа movie04).
Создаются cad/, fig/, pic/, config.json и run.sh; обработка запускается
отдельно через run.sh / cad/run_video.py.
"""
import argparse
import json
import os
import stat
import sys

import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.dirname(HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True, help='путь к mp4')
    ap.add_argument('--root', default=STAGE, help='каталог этапа (по умолчанию stages/movie04)')
    ap.add_argument('--name', default=None, help='переопределить имя папки')
    ap.add_argument('--calib-t1', type=float, default=15.0, help='окно автокалибровки, с')
    ap.add_argument('--track-t1', type=float, default=None, help='конец трекинга; по умолчанию всё видео')
    ap.add_argument('--k', type=float, default=16.0)
    ap.add_argument('--edge-y-min', type=int, default=None,
                    help='ограничение поиска кромки стола, px')
    ap.add_argument('--edge-y-max', type=int, default=None)
    ap.add_argument('--select', type=int, default=None, help='номер кандидата коридора (с 1)')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()

    video = os.path.abspath(args.video)
    if not os.path.exists(video):
        sys.exit(f'нет файла видео: {video}')
    name = args.name or os.path.splitext(os.path.basename(video))[0]
    root = os.path.abspath(args.root)
    outdir = os.path.join(root, name)

    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        sys.exit(f'видео не открывается: {video}')
    fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()
    duration = n / fps

    cfg_path = os.path.join(outdir, 'config.json')
    if os.path.exists(cfg_path) and not args.force:
        sys.exit(f'папка уже сконфигурирована: {outdir} (--force для перезаписи config)')
    for sub in ('cad', 'fig', 'pic'):
        os.makedirs(os.path.join(outdir, sub), exist_ok=True)

    cfg = dict(
        name=name,
        video=os.path.basename(video),
        video_path=video,
        width=width, height=height, fps=fps, n_frames=n, duration_s=duration,
        calib=dict(t0=0.0, t1=min(args.calib_t1, duration), step=3,
                   radius_min=6, radius_max=32,
                   edge_y=([args.edge_y_min, args.edge_y_max]
                           if args.edge_y_min is not None and args.edge_y_max is not None else None)),
        validate=dict(t0=0.0, t1=min(args.calib_t1, duration)),
        track=dict(t0=0.0, t1=args.track_t1),
        k=args.k,
        select=args.select,
    )
    with open(cfg_path, 'w') as f:
        json.dump(cfg, f, indent=1, ensure_ascii=False)

    run = os.path.join(outdir, 'run.sh')
    with open(run, 'w') as f:
        f.write('#!/bin/bash\n'
                'set -e\n'
                'DIR="$(cd "$(dirname "$0")" && pwd)"\n'
                'exec python3 "$DIR/../cad/run_video.py" "$DIR" "$@"\n')
    os.chmod(run, os.stat(run).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    interview = os.path.join(outdir, 'Interview.md')
    if not os.path.exists(interview):
        with open(interview, 'w') as f:
            f.write(f"""# Интервью по видео `{name}`

Дата: {__import__('datetime').date.today().isoformat()}  
Видео: `{video}`  
Окно калибровки: {min(args.calib_t1, duration):.2f} с; трекинг: всё видео.

## Вопросы и решения

- Имя папки — basename mp4 без расширения (решение этапа movie04).
- Обрабатывается всё видео; адекватность проверяется на первых 15 с
  до полного прогона.
- Порог/выбор кандидата коридора: {('кандидат ' + str(args.select)) if args.select else 'авто'}.
- k = {args.k:.0f}; шарик Ø10 мм — наследуются из movie03.
""")

    print(f'видео {os.path.basename(video)}: {width}x{height}, {fps:.2f} fps, '
          f'{n} кадров ({duration:.2f} с)')
    print('папка:', outdir)
    print('config:', cfg_path)
    print('запуск:', run)


if __name__ == '__main__':
    main()
