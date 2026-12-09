#!/usr/bin/env python3
"""Трекер кромки стола одной линией и ректификация клипа.

Кромка (нижняя граница деревянной доски) ищется в нескольких узких
x-полосах по обе стороны от шарика.  В каждой полосе берётся максимум
отклика ``светлое -> тёмное`` в фиксированном диапазоне y.  Наклон
оценивается по медианам левой и правой групп полос, высота кромки в
опорном x — по медиане экстраполяций от всех полос.  Это устойчиво к
одной-двум полосам, попавшим на пружину/плиту.

Поворот выполняется вокруг точки (x_ref, y) на кромке, поэтому кромка
остаётся на месте и становится горизонтальной.

Пример:
  python3 edge_line.py ../../../measurement/video3.mp4 \
      --t0 0 --t1 240 --outdir ../video3/cad
"""
import argparse
import csv
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import Video, row_edge_score, edge_subpix  # noqa: E402

BANDS = ((140, 170), (180, 210), (220, 250),
         (430, 460), (470, 500), (510, 540))
Y_LO, Y_HI = 530, 630
TABLE_PERIOD_S = 2.03


def band_measurements(g, bands=BANDS, y_lo=Y_LO, y_hi=Y_HI):
    xs, ys, ws = [], [], []
    for xa, xb in bands:
        sc, d, _ = row_edge_score(g, +1, x_lo=xa, x_hi=xb)
        k = y_lo + int(np.argmax(sc[y_lo:y_hi + 1]))
        strength = float(sc[k])
        if strength < 3.0:
            continue
        y = k + (edge_subpix(d, k) - k)
        xs.append((xa + xb) / 2.0)
        ys.append(float(y))
        ws.append(strength)
    if len(xs) < 4:
        return None
    return np.array(xs), np.array(ys), np.array(ws)


def group_slope(xs, ys, x_ref):
    """Наклон по медианам левой и правой групп полос."""
    left, right = xs < x_ref, xs > x_ref
    if left.sum() < 2 or right.sum() < 2:
        return None
    xl, xr = float(np.median(xs[left])), float(np.median(xs[right]))
    if abs(xr - xl) < 20:
        return None
    yl, yr = float(np.median(ys[left])), float(np.median(ys[right]))
    return (yr - yl) / (xr - xl)


def track(video_path, t0, t1, x_ref=420.0, bands=BANDS,
          y_lo=Y_LO, y_hi=Y_HI):
    """Трек кромки.  Кадры читаются последовательно с начала файла,
    чтобы индексы кадров совпадали с настоящими (OpenCV seek в mp4
    иногда промахивается на несколько кадров)."""
    video = Video(video_path)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f'не открывается видео: {video_path}')
    fps = video.fps
    i0 = int(round(t0 * fps))
    i1 = min(video.n, int(round(t1 * fps)))
    for _ in range(i0):
        if not cap.grab():
            break
    rows = []
    y_prev = None
    m_smooth = None
    m_hist = []
    for i in range(i0, i1):
        ok, im = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        meas = band_measurements(g, bands, y_lo, y_hi)
        valid = meas is not None
        y = y_prev if y_prev is not None else np.nan
        angle = np.nan
        if valid:
            xs, ys, ws = meas
            m_est = group_slope(xs, ys, x_ref)
            if m_smooth is None:
                m_smooth = m_est if (m_est is not None and abs(m_est) < 0.2) else 0.09
                m_hist = [m_smooth]
            elif m_est is not None and abs(m_est) < 0.2:
                m_hist.append(m_est)
                if len(m_hist) > 31:
                    m_hist.pop(0)
                m_smooth = float(np.median(m_hist))
            # высота в x_ref — медиана экстраполяций каждой полосой
            y420 = ys + m_smooth * (x_ref - xs)
            y_med = float(np.median(y420))
            r = np.abs(y420 - y_med)
            mad = 1.4826 * np.median(r) + 1e-6
            keep = r < max(2.5, 3.0 * mad)
            if keep.sum() >= 3:
                y_new = float(np.average(y420[keep], weights=ws[keep]))
            else:
                y_new = y_med
            coherent = (keep.sum() >= 5 and mad < 1.5)
            ok_jump = (y_prev is None or abs(y_new - y_prev) < 12.0)
            if (coherent or ok_jump) and 545.0 < y_new < 640.0:
                y = y_new
                y_prev = y_new
                angle = float(np.degrees(np.arctan(m_smooth)))
            else:
                valid = False
        strength = float(np.median(meas[2])) if meas is not None else 0.0
        rows.append(dict(frame=i, t=round(i / fps, 5),
                         y=round(float(y), 3) if np.isfinite(y) else '',
                         m=round(float(m_smooth), 6) if m_smooth is not None else '',
                         angle_deg=round(float(angle), 4) if np.isfinite(angle) else '',
                         n=len(meas[0]) if meas is not None else 0,
                         strength=round(strength, 2),
                         valid=int(valid)))
        if len(rows) % 1000 == 0:
            print(f'  {len(rows)} кадров, t={i / fps:.1f}, y={y:.1f}, '
                  f'угол={angle:.2f}', flush=True)
    cap.release()
    return rows


def fill_gaps(rows, max_gap=40, period_s=TABLE_PERIOD_S):
    """Заполнение провалов: локальная синусоида + дрейф, иначе кубика."""
    y = np.array([float(r['y']) if r['y'] != '' else np.nan for r in rows])
    n = len(y)
    valid = np.isfinite(y)
    interp = np.zeros(n, bool)
    if valid.sum() < 8:
        return rows
    fps = 1.0 / np.median(np.diff([float(r['t']) for r in rows[:min(n, 100)]]))
    omega = 2.0 * np.pi / max(period_s * fps, 1.0)  # рад/кадр
    i = 0
    while i < n:
        if valid[i]:
            i += 1
            continue
        j = i
        while j < n and not valid[j]:
            j += 1
        gap = j - i
        if 0 < i and j < n and gap <= max_gap:
            lo = max(0, i - 90)
            hi = min(n, j + 90)
            idx = np.array([k for k in range(lo, hi) if valid[k]], dtype=int)
            ok = False
            if len(idx) >= 20:
                tt = np.arange(lo, hi, dtype=float)
                A = np.vstack([np.ones(len(idx)), idx.astype(float),
                               np.sin(omega * idx), np.cos(omega * idx)]).T
                try:
                    coef, _, _, _ = np.linalg.lstsq(A, y[idx], rcond=None)
                    fill = (coef[0] + coef[1] * np.arange(i, j)
                            + coef[2] * np.sin(omega * np.arange(i, j))
                            + coef[3] * np.cos(omega * np.arange(i, j)))
                    y[i:j] = fill
                    interp[i:j] = True
                    ok = True
                except np.linalg.LinAlgError:
                    ok = False
            if not ok and len(idx) >= 6:
                deg = 3 if len(idx) >= 8 else 1
                coef = np.polyfit(idx, y[idx], deg)
                y[i:j] = np.polyval(coef, np.arange(i, j))
                interp[i:j] = True
        i = j
    if np.isfinite(y).sum() >= 2:
        good = np.where(np.isfinite(y))[0]
        y = np.interp(np.arange(n), good, y[good])
    for k, r in enumerate(rows):
        r['y'] = round(float(y[k]), 3) if np.isfinite(y[k]) else ''
        r['valid'] = int(bool(np.isfinite(y[k])))
        r['interpolated'] = int(bool(interp[k]))
    return rows


def rectify(video_path, out_path, rows, x_ref, t0, t1):
    """Ректификация: поворот вокруг точки кромки (x_ref, y)."""
    cap = cv2.VideoCapture(video_path)
    fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    i0 = int(round(t0 * fps))
    i1 = min(n, int(round(t1 * fps)))
    out = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
    for _ in range(i0):
        if not cap.grab():
            break
    by_frame = {int(r['frame']): r for r in rows}
    last = rows[0]
    for i in range(i0, i1):
        ok, im = cap.read()
        if not ok:
            break
        r = by_frame.get(i, last)
        last = r
        if r['y'] == '':
            out.write(im)
            continue
        m = float(r['m']) if r['m'] != '' else 0.09
        th = np.arctan(m)
        y = float(r['y'])
        c, s = np.cos(th), np.sin(th)
        M = np.array([[c, s, x_ref - c * x_ref - s * y],
                      [-s, c, y + s * x_ref - c * y]], np.float64)
        out.write(cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_REPLICATE))
    cap.release()
    out.release()
    return dict(path=os.path.abspath(out_path), frames=i1 - i0, fps=fps,
                x_ref=x_ref, t0=t0, t1=t1)


def smooth_table(rows, window=11, poly=2):
    """Hampel + Savitzky-Golay по y; сохраняет колебание периода ~2 с."""
    from scipy.signal import medfilt, savgol_filter
    y = np.array([float(r['y']) if r['y'] != '' else np.nan for r in rows])
    if np.isfinite(y).sum() < window + 2:
        return rows
    idx = np.arange(len(y))
    good = np.isfinite(y)
    y = np.interp(idx, idx[good], y[good])
    med = medfilt(y, 5)
    mad = np.median(np.abs(y - med)) + 1e-6
    y = np.where(np.abs(y - med) > max(1.5, 4.0 * mad), med, y)
    y = savgol_filter(y, window, poly)
    for k, r in enumerate(rows):
        r['y'] = round(float(y[k]), 3)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--t0', type=float, default=0.0)
    ap.add_argument('--t1', type=float, default=240.0)
    ap.add_argument('--x-ref', type=float, default=420.0)
    ap.add_argument('--period', type=float, default=TABLE_PERIOD_S)
    ap.add_argument('--outdir', required=True)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    rows = fill_gaps(track(args.video, args.t0, args.t1, x_ref=args.x_ref),
                     period_s=args.period)
    rows = smooth_table(rows)
    csv_path = os.path.join(args.outdir, 'edge_line.csv')
    with open(csv_path, 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)

    active = [r for r in rows if r['valid'] and r['angle_deg'] != '']
    angles = np.array([float(r['angle_deg']) for r in active])
    angle_med = float(np.median(angles)) if len(angles) else 0.0
    m_fixed = float(np.tan(np.radians(angle_med)))
    # постоянный угол ректификации; y кромки в x_ref остаётся пофреймовым
    for r in rows:
        if r['y'] != '':
            r['m'] = round(m_fixed, 6)
            r['angle_deg'] = round(angle_med, 4)
    tilt = dict(video=os.path.basename(args.video), t0=args.t0, t1=args.t1,
                x_ref=args.x_ref,
                angle_median_deg=angle_med,
                angle_fixed_deg=angle_med,
                angle_std_deg=float(np.std(angles)),
                angle_mad_deg=float(np.median(np.abs(angles - angle_med))),
                n_valid=int(sum(r['valid'] for r in rows)),
                n_frames=len(rows),
                n_interp=int(sum(r['interpolated'] for r in rows)),
                edge_y_min=float(min(float(r['y']) for r in rows if r['y'] != '')),
                edge_y_max=float(max(float(r['y']) for r in rows if r['y'] != '')))
    with open(os.path.join(args.outdir, 'tilt.json'), 'w') as f:
        json.dump(tilt, f, indent=1, ensure_ascii=False)

    clip = rectify(args.video, os.path.join(args.outdir, 'rectified.mp4'),
                   rows, args.x_ref, args.t0, args.t1)
    tilt['rectified'] = clip
    with open(os.path.join(args.outdir, 'tilt.json'), 'w') as f:
        json.dump(tilt, f, indent=1, ensure_ascii=False)
    print(json.dumps(tilt, indent=1, ensure_ascii=False))
    print('записано', csv_path)


if __name__ == '__main__':
    main()
