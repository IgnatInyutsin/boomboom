"""Трекер полного диска шарика для video9: 2D-блоб, центр по top+bh/2.

Каждый кадр:
  * локальные 2D-кандидаты «тёмный диск» (dark_disc_score) около
    прогноза; проверка полного диска: секторный контраст, ширина,
    высота, площадь;
  * центр полного диска = (верх + низ)/2 связного блоба на уровне
    полуконтраста; для «шапки» у полосы — верх + полный радиус;
  * узкие ворота по x/y (движение медленное), потеря — короткий
    прогноз, затем локальный повторный поиск; без длинной
    экстраполяции.

Вход: video, calib.json, table.csv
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
R_FULL = 17.0
U_MIN = 16.0
U_MAX = 220.0
MAX_HOLD = 5


def disc_features(gray, e, cx, cy, r):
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
                merged=bool(merged), u=float(e - cy))


def disc_peaks(gray, e, xc, yc, r, dx, dy, topk=10):
    h, w = gray.shape
    R = int(np.ceil(1.7 * r))
    xa = int(max(0, xc - dx - R))
    xb = int(min(w, xc + dx + R + 1))
    ya = int(max(0, yc - dy - R))
    yb = int(min(h, yc + dy + R + 1))
    yb = min(yb, int(e - U_MIN + 2 * r + 1))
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
        f = disc_features(gray, e, cx, cy, r)
        if f is not None:
            f['score0'] = float(mx)
            out.append(f)
        yl = max(0, ml[1] - R)
        yh = min(tmp.shape[0], ml[1] + R + 1)
        xl = max(0, ml[0] - R)
        xh = min(tmp.shape[1], ml[0] + R + 1)
        tmp[yl:yh, xl:xh] = -1e9
    return out


def center_from_blob(c, r):
    # верхняя кромка видна и у полного диска, и у «шапки»; низ может
    # сливаться с полосой/тенью, поэтому центр всегда = верх + r
    cy = c['top'] + r
    cx = c['cx_blob'] if c['full'] else c['cx']
    return cx, cy


def pick(cands, lastx, lasty, r=R_FULL):
    best, bs = None, -1e9
    for c in cands:
        if c['u'] < U_MIN - 2 or c['u'] > U_MAX:
            continue
        if abs(c['cx'] - lastx) > 18:
            continue
        if abs(c['cy'] - lasty) > 24:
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


class Tracker:
    def __init__(self, r, x0):
        self.r = r
        self.x = x0
        self.y = None
        self.vx = self.vy = 0.0
        self.hold = 0
        self.lost = False
        self.reacq = []

    def step(self, gray, e):
        if self.y is None:
            best = None
            for yy in np.arange(e - 60, e - 155, -15):
                cands = disc_peaks(gray, e, self.x, yy, self.r, dx=70, dy=18)
                c = pick(cands, self.x, yy, self.r)
                if c is not None and (best is None or
                                      (c['full'], c['sector_ok'], c['contrast']) >
                                      (best['full'], best['sector_ok'], best['contrast'])):
                    best = c
            if best is None:
                return None
            cx, cy = center_from_blob(best, self.r)
            self.x, self.y = cx, cy
            best = dict(best); best['cx'], best['cy'] = cx, cy
            return best
        if self.lost or self.hold > MAX_HOLD:
            # локальный поиск по всей трубке: только полные диски
            cands = disc_peaks(gray, e, self.x, e - 120.0, self.r, dx=40, dy=180, topk=20)
            fulls = [z for z in cands
                     if (z['full'] or (z['merged'] and z['sector_ok'] >= 8))
                     and z['sector_ok'] >= 8
                     and 1.3 * self.r <= z['bw'] <= 3.9 * self.r
                     and 1.3 * self.r <= z['bh'] <= 3.3 * self.r
                     and z['contrast'] > 45.0 and 10.0 < z['u'] <= 200.0]
            if fulls:
                best = max(fulls, key=lambda z: (z['full'], z['sector_ok'], z['contrast']))
                cx, cy = center_from_blob(best, self.r)
                self.reacq.append((cx, cy))
                if len(self.reacq) > 2:
                    self.reacq.pop(0)
                if len(self.reacq) >= 2:
                    xs = [p[0] for p in self.reacq]
                    ys = [p[1] for p in self.reacq]
                    if max(xs) - min(xs) < 12 and max(ys) - min(ys) < 16:
                        self.lost = False
                        self.hold = 0
                        self.reacq = []
                        self.vx = self.vy = 0.0
                        self.x, self.y = cx, cy
                        best = dict(best)
                        best['cx'], best['cy'] = cx, cy
                        return best
                    self.reacq = self.reacq[-1:]
            self.lost = True
            self.hold = MAX_HOLD + 1
            return None
        px = self.x + self.vx
        py = self.y + self.vy
        cands = disc_peaks(gray, e, px, py, self.r, dx=15, dy=26)
        c = pick(cands, px, py, self.r)
        if c is None:
            self.hold += 1
            if self.hold <= 3:
                cands = disc_peaks(gray, e, self.x, self.y, self.r, dx=22, dy=60)
                c = pick(cands, self.x, self.y + np.clip(self.vy, -8, 8), self.r)
            if c is None:
                return None
        cx, cy = center_from_blob(c, self.r)
        # сглаживание x (центр блоба может дрожать на 1-2 px)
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
    ap.add_argument('--seed-t', type=float, default=20.0)
    ap.add_argument('--seed-x', type=float, default=None)
    ap.add_argument('--r', type=float, default=R_FULL)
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
    n = len(table)
    frame_ids = [int(row['frame']) for row in table]

    t0 = args.t0 if args.t0 is not None else t[0]
    i0 = int(np.searchsorted(t, max(t0, args.seed_t) - 1e-9))
    i1 = len(table) if args.t1 is None else int(np.searchsorted(t, args.t1 + 1e-9))
    x0 = float(args.seed_x if args.seed_x is not None else calib.get('ball_x', 430))
    tracker = Tracker(r, x0)

    rows = []
    for idx in range(i0, i1):
        fid = frame_ids[idx]
        g = video.read(fid)
        if g is None:
            break
        cand = tracker.step(g, e[idx])
        if cand is not None:
            cy = cand['cy']
            top = cand['top']
            rows.append(dict(frame=fid, t=round(float(t[idx]), 5),
                             x=round(cand['cx'], 2), y_center=round(cy, 3),
                             r=int(round(r)), score=round(float(cand['contrast']), 1),
                             top=round(float(top), 2),
                             area=int(round(cand['bh'] * cand['bw'])),
                             contrast=round(float(cand['contrast']), 1),
                             valid=1, source='visible'))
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
    write_csv(args.out, rows)
    nv = sum(1 for row in rows if row['source'] == 'visible')
    ni = sum(1 for row in rows if row['source'] == 'interp')
    na = sum(1 for row in rows if row['source'] == 'absent')
    print(f'кадров {len(rows)}, visible {nv}, interp {ni}, absent {na}')
    print('записано', args.out)


if __name__ == '__main__':
    main()
