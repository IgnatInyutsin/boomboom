"""Параметризованный трекер полного диска шарика (для video4…video8).

Основа — video9/pipeline/track_ball_v6.py, но без жёстких констант:
радиус, границы u, допуск x, сдвиг x и seed задаются через CLI.

Каждый кадр:
  * локальные 2D-кандидаты «тёмный диск» около прогноза;
  * проверка полного диска: 12 секторов, ширина/высота/площадь блоба;
  * центр = верх + r (низ может сливаться с полосой/тенью);
  * узкие ворота, короткий прогноз, локальный перезахват.

Вход: video calib table
Выход: ball.csv (frame,t,x,y_center,r,score,top,area,contrast,valid,source)
"""
import argparse
import csv
import json
import os

import cv2
import numpy as np

from common import Video, dark_disc_score, write_csv

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_HOLD = 5


def disc_features(gray, e, cx, cy, r, u_min, u_max):
    h, w = gray.shape
    R = int(np.ceil(1.8 * r))
    xa, xb = int(round(cx)) - R, int(round(cx)) + R + 1
    ya, yb = int(round(cy)) - R, int(round(cy)) + R + 1
    if xa < 0 or ya < 0 or xb > w or yb > h:
        return None
    patch = gray[ya:yb, xa:xb].astype(np.float32)
    yy, xx = np.mgrid[ya:yb, xa:xb]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    inner = patch[d <= 0.72 * r]
    ann = patch[(d >= 1.22 * r) & (d <= 1.65 * r)]
    if len(inner) < 12 or len(ann) < 24:
        return None
    imed, amed = float(np.median(inner)), float(np.median(ann))
    thr = 0.5 * (imed + amed)
    contrast = amed - imed
    ang = np.arctan2(yy - cy, xx - cx)
    sector_ok = 0
    for k in range(12):
        a0 = -np.pi + 2 * np.pi * k / 12
        a1 = a0 + 2 * np.pi / 12
        m1 = (ang >= a0) & (ang < a1) & (d <= 0.72 * r)
        m2 = (ang >= a0) & (ang < a1) & (d >= 1.22 * r) & (d <= 1.65 * r)
        if m1.sum() > 4 and m2.sum() > 8:
            if float(np.median(patch[m2]) - np.median(patch[m1])) > 14.0:
                sector_ok += 1
    m = (patch < thr).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m, 8)
    lx = min(max(int(round(cx)) - xa, 0), m.shape[1] - 1)
    ly = min(max(int(round(cy)) - ya, 0), m.shape[0] - 1)
    k = lab[ly, lx]
    if k == 0:
        ys, xs = np.where(m > 0)
        if len(xs) == 0:
            return None
        dd = (xs - lx) ** 2 + (ys - ly) ** 2
        j = int(np.argmin(dd))
        k = lab[ys[j], xs[j]]
        if k == 0:
            return None
    bx, by, bw, bh, area = stats[k]
    top = float(by + ya)
    full = (1.35 * r <= bw <= 2.8 * r and 1.4 * r <= bh <= 2.8 * r
            and 0.28 * np.pi * r * r <= area <= 1.2 * np.pi * r * r
            and sector_ok >= 8)
    cap = (1.45 * r <= bw <= 2.95 * r and 0.35 * r <= bh <= 1.9 * r
           and 0.16 * np.pi * r * r <= area <= 0.75 * np.pi * r * r
           and sector_ok >= 5)
    merged = (bw <= 4.0 * r and bh <= 3.2 * r and sector_ok >= 7
              and area <= 2.6 * np.pi * r * r and not full)
    return dict(cx=float(cx), cy=float(cy), cx_blob=float(cent[k][0] + xa),
                cy_blob=float(cent[k][1] + ya), top=top, bw=int(bw), bh=int(bh),
                area=int(area), contrast=float(contrast),
                sector_ok=int(sector_ok), full=bool(full), cap=bool(cap),
                merged=bool(merged), u=float(e - cy),
                u_min=u_min, u_max=u_max)


def disc_peaks(gray, e, xc, yc, r, dx, dy, u_min, u_max, topk=10):
    h, w = gray.shape
    R = int(np.ceil(1.7 * r))
    xa = int(max(0, xc - dx - R))
    xb = int(min(w, xc + dx + R + 1))
    ya = int(max(0, yc - dy - R))
    yb = int(min(h, yc + dy + R + 1))
    yb = min(yb, int(e - u_min + 2 * r + 1))
    if xb - xa < 2 * R + 2 or yb - ya < 2 * R + 2:
        return []
    sc = dark_disc_score(gray[ya:yb, xa:xb], r)
    tmp = sc.copy()
    out = []
    for _ in range(topk):
        _, mx, _, ml = cv2.minMaxLoc(tmp)
        if mx <= 2.0:
            break
        cx = ml[0] + xa + R
        cy = ml[1] + ya + R
        f = disc_features(gray, e, cx, cy, r, u_min, u_max)
        if f is not None:
            f['score0'] = float(mx)
            out.append(f)
        yl = max(0, ml[1] - R)
        yh = min(tmp.shape[0], ml[1] + R + 1)
        xl = max(0, ml[0] - R)
        xh = min(tmp.shape[1], ml[0] + R + 1)
        tmp[yl:yh, xl:xh] = -1e9
    return out


def center_from_blob(c, r, x_shift):
    cy = c['top'] + r
    cx = (c['cx_blob'] if c['full'] else c['cx']) + x_shift
    return cx, cy


def pick(cands, lastx, lasty, r, u_min, u_max, x_tol):
    best, bs = None, -1e9
    y_tol = max(18.0, 1.25 * r)
    for c in cands:
        if c['u'] < u_min - 2 or c['u'] > u_max:
            continue
        if abs(c['cx'] - lastx) > x_tol:
            continue
        if abs(c['cy'] - lasty) > y_tol:
            continue
        if c['bw'] > 3.4 * r or c['bh'] > 3.1 * r or c['area'] > 2.3 * np.pi * r * r:
            continue
        if not (c['full'] or c['cap'] or c['merged']):
            continue
        dist = np.hypot(c['cx'] - lastx, (c['cy'] - lasty) / 1.5)
        sc = (14.0 * c['full'] + 4.0 * c['cap'] + 1.5 * c['sector_ok']
              + 0.35 * c['contrast'] - 1.1 * dist)
        if sc > bs:
            bs, best = sc, c
    return best


def _subpix_cross(vals, i0, thr, direction):
    n = len(vals)
    k = int(i0)
    for _ in range(n):
        k2 = k + direction
        if not (0 <= k2 < n):
            return None
        a, b = float(vals[k]), float(vals[k2])
        if a <= thr < b:
            return k + direction * (thr - a) / max(b - a, 1e-6)
        k = k2
    return None


def measure_1d(gray, x, pcy, e, r, u_min, u_max, ysearch=20.0):
    """1D-контроль: верхняя кромка тёмного прогона у предсказания."""
    h, w = gray.shape
    half = max(3, int(round(0.32 * r)))
    xa = max(0, int(round(x)) - half)
    xb = min(w, int(round(x)) + half + 1)
    ya = max(0, int(round(pcy - 2.8 * r)))
    yb = min(h, int(round(pcy + 2.8 * r)))
    if xb - xa < 3 or yb - ya < 8:
        return None
    patch = gray[ya:yb, xa:xb].astype(np.float32)
    p = np.percentile(patch, 40, axis=1)
    p = np.convolve(p, np.ones(3) / 3.0, 'same')
    n = len(p)
    ci = min(max(int(round(pcy)) - ya, 3), n - 4)
    core = float(np.median(p[max(0, ci - int(0.8 * r)):min(n, ci + int(0.8 * r))]))
    ref = np.r_[p[max(0, ci - int(2.4 * r)):max(1, ci - int(1.4 * r))],
                p[min(n - 1, ci + int(1.4 * r)):min(n, ci + int(2.4 * r))]]
    bg = float(np.percentile(ref, 75)) if ref.size >= 4 else core + 30.0
    if bg < core:
        bg = core + 30.0
    contrast = bg - core
    if contrast < 25.0:
        return None
    thr = core + 0.5 * contrast
    dark = p < thr
    for i in range(1, n - 1):
        if not dark[i] and dark[i - 1] and dark[i + 1]:
            dark[i] = True
    runs = []
    k = 0
    while k < n:
        if not dark[k]:
            k += 1
            continue
        j = k
        while j < n and dark[j]:
            j += 1
        runs.append((ya + k, ya + j - 1, j - k))
        k = j
    pred_top = pcy - r
    best = None
    for t0, t1, ln in runs:
        if ln < 0.5 * 2 * r or ln > 2.6 * 2 * r:
            continue
        if abs(t0 - pred_top) > ysearch + 4:
            continue
        top = _subpix_cross(p, t0, thr, -1)
        if top is None:
            top = t0
        center = top + r
        u = e - center
        if u < u_min - 2 or u > u_max:
            continue
        score = contrast - 4.0 * abs(t0 - pred_top) / max(ysearch, 1.0)
        cand = dict(cx=float(x), cy=float(center), top=float(top),
                    bottom=float(t1), bw=int(round(2 * r)), bh=int(round(ln)),
                    area=int(round(2 * r * ln)), contrast=float(contrast),
                    sector_ok=6, full=False, cap=True, merged=False,
                    u=float(u), score0=score)
        if best is None or cand['score0'] > best['score0']:
            best = cand
    return best


class Tracker:
    def __init__(self, r, x0, u_min, u_max, x_tol, x_shift, y0=None):
        self.r = r
        self.x = x0
        self.y = y0
        self.u_min = u_min
        self.u_max = u_max
        self.x_tol = x_tol
        self.x_shift = x_shift
        self.vx = self.vy = 0.0
        self.hold = 0
        self.lost = False
        self.reacq = []

    def pred(self):
        if self.x is None or self.y is None:
            return None
        return (self.x + self.vx, self.y + self.vy)

    def step(self, gray, e, prior=None):
        if prior is not None and self.y is not None:
            # prior не может перескакивать на трубку/раму: ворота по центру
            lim = max(2.5 * self.r, 45.0)
            if abs(float(prior[1]) - self.y) > lim or abs(float(prior[0]) - self.x) > lim:
                prior = None
        if prior is not None:
            px, py = float(prior[0]), float(prior[1])
            wimg = gray.shape[1]
            if not (0.15 * wimg < px < 0.85 * wimg):
                prior = None
            # локальное уточнение вокруг prior; без ухода на трубку
            cands = disc_peaks(gray, e, px, py, self.r,
                               dx=min(12.0, self.x_tol), dy=18.0,
                               u_min=self.u_min, u_max=self.u_max)
            c = pick(cands, px, py, self.r, self.u_min, self.u_max,
                     min(12.0, self.x_tol))
            if c is not None:
                cx, cy = center_from_blob(c, self.r, self.x_shift)
                if not (0.42 * gray.shape[1] < cx < 0.57 * gray.shape[1]):
                    c = None
                if c is not None and abs(cx - px) <= 12 and abs(cy - py) <= 18:
                    self.x, self.y = cx, cy
                    self.vx = self.vy = 0.0
                    c = dict(c); c['cx'], c['cy'] = cx, cy
                    return c
            m = measure_1d(gray, px, py, e, self.r, self.u_min, self.u_max,
                           ysearch=14.0)
            if m is not None and not (0.42 * gray.shape[1] < m['cx'] < 0.57 * gray.shape[1]):
                m = None
            if m is not None and abs(m['cy'] - py) <= 14:
                self.x, self.y = m['cx'], m['cy']
                self.vx = self.vy = 0.0
                return m
            self.x, self.y = px, py
            self.vx = self.vy = 0.0
            return dict(cx=px, cy=py, top=py - self.r, bottom=py + self.r,
                        width=2 * self.r, bw=int(round(2 * self.r)),
                        bh=int(round(2 * self.r)), r=self.r, contrast=0.0,
                        score=0.0, len=2 * self.r, full=True, sector_ok=0)
        if self.y is None:
            best = None
            ystart = e - max(10.0, self.u_min)
            ystop = e - self.u_max
            for yy in np.arange(ystart, ystop, -15.0):
                cands = disc_peaks(gray, e, self.x, yy, self.r,
                                   dx=max(70.0, 3 * self.x_tol), dy=18,
                                   u_min=self.u_min, u_max=self.u_max)
                c = pick(cands, self.x, yy, self.r, self.u_min, self.u_max,
                         max(28.0, 1.6 * self.x_tol))
                if c is not None and (best is None or
                                      (c['full'], c['sector_ok'], c['contrast']) >
                                      (best['full'], best['sector_ok'], best['contrast'])):
                    best = c
            if best is None:
                return None
            cx, cy = center_from_blob(best, self.r, self.x_shift)
            self.x, self.y = cx, cy
            best = dict(best); best['cx'], best['cy'] = cx, cy
            return best
        if self.lost or self.hold > MAX_HOLD:
            cands = disc_peaks(gray, e, self.x, e - 0.5 * (self.u_min + self.u_max),
                               self.r, dx=1.6 * self.x_tol, dy=1.2 * self.u_max,
                               u_min=self.u_min, u_max=self.u_max, topk=20)
            plaus = [z for z in cands
                     if (z['full'] or (z['merged'] and z['sector_ok'] >= 8))
                     and z['sector_ok'] >= 8
                     and 1.3 * self.r <= z['bw'] <= 3.9 * self.r
                     and 1.3 * self.r <= z['bh'] <= 3.3 * self.r
                     and z['contrast'] > 45.0
                     and (self.u_min - 5) < z['u'] <= min(self.u_max, 200.0)]
            if plaus:
                best = max(plaus, key=lambda z: (z['full'], z['sector_ok'], z['contrast']))
                cx, cy = center_from_blob(best, self.r, self.x_shift)
                self.reacq.append((cx, cy))
                if len(self.reacq) > 2:
                    self.reacq.pop(0)
                if len(self.reacq) >= 2:
                    xs = [p[0] for p in self.reacq]
                    ys = [p[1] for p in self.reacq]
                    if max(xs) - min(xs) < 14 and max(ys) - min(ys) < 18:
                        self.lost = False
                        self.hold = 0
                        self.reacq = []
                        self.vx = self.vy = 0.0
                        self.x, self.y = cx, cy
                        best = dict(best); best['cx'], best['cy'] = cx, cy
                        return best
                    self.reacq = self.reacq[-1:]
            self.lost = True
            self.hold = MAX_HOLD + 1
            return None
        px = self.x + self.vx
        py = self.y + self.vy
        cands = disc_peaks(gray, e, px, py, self.r, dx=self.x_tol,
                           dy=max(18.0, 1.1 * self.r),
                           u_min=self.u_min, u_max=self.u_max)
        c = pick(cands, px, py, self.r, self.u_min, self.u_max, self.x_tol)
        if c is None:
            self.hold += 1
            if self.hold <= 3:
                cands = disc_peaks(gray, e, self.x, self.y, self.r,
                                   dx=1.5 * self.x_tol, dy=2.4 * self.r,
                                   u_min=self.u_min, u_max=self.u_max)
                c = pick(cands, self.x, self.y + np.clip(self.vy, -8, 8),
                         self.r, self.u_min, self.u_max, 1.5 * self.x_tol)
            if c is None:
                m = measure_1d(gray, px, py, e, self.r, self.u_min, self.u_max,
                               ysearch=max(16.0, 0.9 * self.r))
                if m is not None and not (0.42 * gray.shape[1] < m['cx'] < 0.57 * gray.shape[1]):
                    m = None
                if m is None:
                    m = measure_1d(gray, self.x, self.y + np.clip(self.vy, -8, 8),
                                   e, self.r, self.u_min, self.u_max,
                                   ysearch=max(18.0, 1.1 * self.r))
                    if m is not None and not (0.42 * gray.shape[1] < m['cx'] < 0.57 * gray.shape[1]):
                        m = None
                if m is None:
                    return None
                c = m
                cx, cy = m['cx'], m['cy']
                self.vx = float(np.clip(0.5 * self.vx + 0.5 * (cx - self.x), -8, 8))
                self.vy = float(np.clip(0.5 * self.vy + 0.5 * (cy - self.y), -12, 12))
                self.x, self.y = cx, cy
                self.hold = 0
                return c
        cx, cy = center_from_blob(c, self.r, self.x_shift)
        if not (0.42 * gray.shape[1] < cx < 0.57 * gray.shape[1]):
            return None
        if abs(cx - self.x) <= 8:
            cx = 0.5 * cx + 0.5 * self.x
        dx = cx - self.x
        dy = cy - self.y
        self.vx = float(np.clip(0.5 * self.vx + 0.5 * dx, -8, 8))
        self.vy = float(np.clip(0.5 * self.vy + 0.5 * dy, -12, 12))
        self.x, self.y = cx, cy
        self.hold = 0
        c = dict(c)
        c['cx'], c['cy'] = cx, cy
        return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('calib')
    ap.add_argument('table')
    ap.add_argument('--out', required=True)
    ap.add_argument('--t0', type=float, default=None)
    ap.add_argument('--t1', type=float, default=None)
    ap.add_argument('--seed-t', type=float, default=None)
    ap.add_argument('--seed-x', type=float, default=None)
    ap.add_argument('--seed-y', type=float, default=None)
    ap.add_argument('--r', type=float, required=True)
    ap.add_argument('--u-min', type=float, default=16.0)
    ap.add_argument('--u-max', type=float, default=220.0)
    ap.add_argument('--x-tol', type=float, default=26.0)
    ap.add_argument('--x-shift', type=float, default=0.0)
    ap.add_argument('--prior', default=None)
    args = ap.parse_args()

    calib = json.load(open(args.calib))
    table = list(csv.DictReader(open(args.table)))
    t = np.array([float(row['t']) for row in table])
    e = np.array([float(row['y']) if row['y'] else np.nan for row in table])
    if np.isnan(e).any():
        good = np.where(np.isfinite(e))[0]
        e = np.interp(np.arange(len(e)), good, e[good])
    r = float(args.r)
    video = Video(args.video)
    frame_ids = [int(row['frame']) for row in table]

    t0 = args.t0 if args.t0 is not None else t[0]
    seed_t = args.seed_t if args.seed_t is not None else t0
    i0 = int(np.searchsorted(t, max(t0, seed_t) - 1e-9))
    i1 = len(table) if args.t1 is None else int(np.searchsorted(t, args.t1 + 1e-9))
    x0 = float(args.seed_x if args.seed_x is not None else calib.get('ball_x', 430))
    tracker = Tracker(r, x0, args.u_min, args.u_max, args.x_tol, args.x_shift,
                      y0=args.seed_y)
    priors = {}
    if args.prior:
        for row in csv.DictReader(open(args.prior)):
            if row.get('y_center', '') != '':
                priors[int(row['frame'])] = (float(row['x']), float(row['y_center']),
                                             row.get('source', 'visible'))

    rows = []
    for idx in range(i0, i1):
        fid = frame_ids[idx]
        g = video.read(fid)
        if g is None:
            break
        cand = tracker.step(g, e[idx], prior=priors.get(fid))
        if cand is not None:
            psrc = priors.get(fid, (None, None, 'visible'))[2]
            src = 'interp' if (cand.get('contrast', 1) == 0.0 and psrc == 'interp') else 'visible'
            rows.append(dict(frame=fid, t=round(float(t[idx]), 5),
                             x=round(cand['cx'], 2), y_center=round(cand['cy'], 3),
                             r=int(round(r)), score=round(float(cand['contrast']), 1),
                             top=round(float(cand['top']), 2),
                             area=int(round(cand['bh'] * cand['bw'])),
                             contrast=round(float(cand['contrast']), 1),
                             valid=1, source=src))
        else:
            rows.append(dict(frame=fid, t=round(float(t[idx]), 5), x='', y_center='',
                             r=int(round(r)), score='', top='', area='', contrast='',
                             valid=0, source='absent'))
        if (idx - i0 + 1) % 500 == 0:
            print(f'  {idx - i0 + 1}/{i1 - i0}', flush=True)

    yv = np.array([float(row['y_center']) if row['y_center'] != '' else np.nan for row in rows])
    xv = np.array([float(row['x']) if row['x'] != '' else np.nan for row in rows])
    vis = np.isfinite(yv)
    k = 0
    while k < len(rows):
        if vis[k]:
            k += 1
            continue
        j = k
        while j < len(rows) and not vis[j]:
            j += 1
        if 0 < k and j < len(rows) and (j - k) <= 4:
            for q in range(k, j):
                w1 = (j - q) / (j - k)
                w2 = (q - k) / (j - k)
                rows[q]['x'] = round(float(w1 * xv[k - 1] + w2 * xv[j]), 2)
                rows[q]['y_center'] = round(float(w1 * yv[k - 1] + w2 * yv[j]), 3)
                rows[q]['valid'] = 1
                rows[q]['source'] = 'interp'
        k = j
    # Hampel: одиночные скачки центра > 3.5r — выбросы prior/кандидата
    yv = np.array([float(row['y_center']) if row['y_center'] != '' else np.nan for row in rows])
    xv = np.array([float(row['x']) if row['x'] != '' else np.nan for row in rows])
    good = np.isfinite(yv) & np.isfinite(xv)
    thr = max(3.5 * r, 60.0)
    for i in range(2, len(rows) - 2):
        if not good[i]:
            continue
        idx = [j for j in range(i - 2, i + 3) if good[j] and j != i]
        if len(idx) < 2:
            continue
        my = float(np.median(yv[idx])); mx = float(np.median(xv[idx]))
        if abs(yv[i] - my) > thr or abs(xv[i] - mx) > thr:
            yv[i] = my; xv[i] = mx
            rows[i]['y_center'] = round(my, 3)
            rows[i]['x'] = round(mx, 2)
            if rows[i]['source'] == 'visible':
                rows[i]['source'] = 'interp'
    write_csv(args.out, rows)
    nv = sum(1 for row in rows if row['source'] == 'visible')
    ni = sum(1 for row in rows if row['source'] == 'interp')
    na = sum(1 for row in rows if row['source'] == 'absent')
    print(f'кадров {len(rows)}, visible {nv}, interp {ni}, absent {na}')
    print('записано', args.out)


if __name__ == '__main__':
    main()
