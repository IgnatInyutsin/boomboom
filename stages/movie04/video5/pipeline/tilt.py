#!/usr/bin/env python3
"""Оценка наклона стола и ректификация клипа.

Стол в кадре — длинная прямая кромка.  Для каждого сэмпла кадра берём
вертикальный градиент по столбцам в области стола, находим положение
кромки в каждом столбце и робастно подгоняем прямую y=a*x+b.  Угол
наклона theta = atan(a) — это крен камеры в плоскости кадра.

Ректификация: поворот кадра на theta вокруг центра делает кромку
горизонтальной.  После этого обычный row-based трекер стола работает
корректно.

Пример:
  python3 tilt.py video3.mp4 --t0 120 --t1 135 --outdir tilt_test/cad
"""
import argparse
import json
import os

import cv2
import numpy as np


def fit_edge_line(gray, roi=(40, 560, 680, 740), min_len=150, max_angle=20.0):
    """Робастная линия кромки стола через HoughLinesP.

    Возвращает (angle_deg, x1, y1, x2, y2, length).  Угол — наклон
    кромки в плоскости кадра: + означает «вниз вправо».
    """
    x0, y0, x1r, y1r = roi
    roi_img = gray[y0:y1r, x0:x1r]
    edges = cv2.Canny(roi_img, 40, 120)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 1800, threshold=60,
                            minLineLength=min_len, maxLineGap=20)
    if lines is None:
        return None
    best = None
    for l in lines.reshape(-1, 4):
        xa, ya, xb, yb = [int(z) for z in l]
        dx, dy = xb - xa, yb - ya
        if dx == 0:
            continue
        ang = float(np.degrees(np.arctan2(dy, dx)))
        if abs(ang) > max_angle:
            continue
        ln = float(np.hypot(dx, dy))
        if best is None or ln > best[0]:
            best = (ln, ang, xa + x0, ya + y0, xb + x0, yb + y0)
    if best is None:
        return None
    ln, ang, xa, ya, xb, yb = best
    return ang, xa, ya, xb, yb, ln


def estimate(video_path, t0, t1, step=0.5):
    cap = cv2.VideoCapture(video_path)
    fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    angles, rows = [], []
    t = t0
    while t < t1:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(t * fps)))
        ok, im = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        fit = fit_edge_line(g)
        if fit is not None:
            ang, xa, ya, xb, yb, ln = fit
            angles.append(ang)
            rows.append(dict(t=round(t, 3), angle_deg=round(ang, 4),
                             length_px=round(ln, 1),
                             x1=xa, y1=ya, x2=xb, y2=yb))
        t += step
    cap.release()
    if not angles:
        raise RuntimeError('не удалось оценить наклон: кромка не найдена')
    med = float(np.median(angles))
    mad = float(np.median(np.abs(np.array(angles) - med)))
    # представительная линия: самая длинная среди близких к медиане
    near = [r for r in rows if abs(r['angle_deg'] - med) <= max(1.0, 3 * mad)]
    line = max(near, key=lambda r: r['length_px']) if near else max(rows, key=lambda r: r['length_px'])
    return dict(video=os.path.basename(video_path), t0=t0, t1=t1,
                angle_deg=med, angle_std_deg=float(np.std(angles)),
                angle_mad_deg=mad, n_samples=len(angles),
                line=line, samples=rows)


def rectify(video_path, out_path, t0, t1, angle_deg):
    cap = cv2.VideoCapture(video_path)
    fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    i0, i1 = int(round(t0 * fps)), min(n, int(round(t1 * fps)))
    out = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle_deg, 1.0)
    for i in range(i0, i1):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, im = cap.read()
        if not ok:
            break
        out.write(cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_REPLICATE))
    cap.release()
    out.release()
    return dict(path=out_path, frames=i1 - i0, fps=fps, angle_deg=angle_deg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--t0', type=float, required=True)
    ap.add_argument('--t1', type=float, required=True)
    ap.add_argument('--angle', type=float, default=None,
                    help='если задан, не оценивать, а использовать этот угол')
    ap.add_argument('--outdir', required=True)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    if args.angle is None:
        tilt = estimate(args.video, args.t0, args.t1)
    else:
        tilt = dict(video=os.path.basename(args.video), t0=args.t0, t1=args.t1,
                    angle_deg=args.angle, angle_std_deg=None, angle_mad_deg=None,
                    n_samples=0, samples=[])
    clip = rectify(args.video, os.path.join(args.outdir, 'rectified.mp4'),
                   args.t0, args.t1, tilt['angle_deg'])
    tilt['rectified'] = clip
    out = os.path.join(args.outdir, 'tilt.json')
    with open(out, 'w') as f:
        json.dump(tilt, f, indent=1, ensure_ascii=False)
    print(f"наклон {tilt['angle_deg']:.3f}° "
          f"(std {tilt['angle_std_deg']}, MAD {tilt['angle_mad_deg']}); "
          f"кадров {clip['frames']}")
    print('записано', out)
    print('записано', clip['path'])


if __name__ == '__main__':
    main()
