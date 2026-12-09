#!/usr/bin/env python3
"""Сводка по выбранному интервалу полного прогона.

Нужна, когда в видео есть подготовка сцены (ручная установка трубки,
камера) и полный файл нельзя описывать одним числом.  Считает те же
величины, что build_measurements, но только по кадрам/ударам интервала:
покрытие, удары, e, участки полёта, k_traj, период и локальный ход стола.
"""
import argparse
import csv
import json
import math
import os

import numpy as np


def load_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return float(s) if s not in ('', None) else np.nan
    except (TypeError, ValueError):
        return np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--calib', required=True)
    ap.add_argument('--measurements', required=True)
    ap.add_argument('--impacts', required=True)
    ap.add_argument('--summary', required=True)
    ap.add_argument('--t0', type=float, required=True)
    ap.add_argument('--t1', type=float, required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    calib = json.load(open(args.calib))
    summary = json.load(open(args.summary))
    rows = load_csv(args.measurements)
    frames = [r for r in rows if r.get('row_type') == 'frame'
              and args.t0 <= num(r['t_video']) <= args.t1]
    impacts = [r for r in load_csv(args.impacts)
               if args.t0 <= num(r['t_video']) <= args.t1]
    k = float(summary.get('slow_motion_k', calib.get('slow_motion_k', 16.0)))
    s = float(calib.get('s_px_per_mm', np.nan))

    t = np.array([num(r['t_video']) for r in frames])
    zt = np.array([num(r['z_table_mm']) for r in frames])
    yb = np.array([num(r['ball_center_y']) for r in frames])
    valid = np.isfinite(yb)

    jumps = [abs(yb[i] - yb[i - 1]) for i in range(1, len(yb))
             if np.isfinite(yb[i]) and np.isfinite(yb[i - 1])]

    # локальный ход стола по периодам (переходы z_table снизу вверх)
    zc = zt - np.nanmean(zt)
    cross = []
    for i in range(1, len(t)):
        if np.isfinite(zc[i - 1]) and np.isfinite(zc[i]) and zc[i - 1] < 0 <= zc[i]:
            den = zc[i] - zc[i - 1]
            fr = -zc[i - 1] / den if abs(den) > 1e-9 else 0.0
            cross.append(t[i - 1] + fr * (t[i] - t[i - 1]))
    periods = np.diff(cross) if len(cross) >= 2 else np.array([])
    strokes = []
    for a, b in zip(cross[:-1], cross[1:]):
        m = (t >= a) & (t <= b)
        if m.sum() > 3 and np.isfinite(zt[m]).any():
            strokes.append(np.nanmax(zt[m]) - np.nanmin(zt[m]))

    fits = [f for f in summary.get('flight_fits', [])
            if args.t0 <= f.get('t0', -1) and f.get('t1', 1e18) <= args.t1]
    accs = np.array([f['acc'] for f in fits]) if fits else np.array([])
    rmss = np.array([f['rms'] for f in fits]) if fits else np.array([])
    a_med = float(np.median(accs)) if len(accs) else np.nan
    a_real = a_med * k * k if np.isfinite(a_med) else np.nan
    k_traj = math.sqrt(9810.0 / abs(a_med)) if np.isfinite(a_med) and a_med < 0 else None
    e = np.array([num(r.get('e')) for r in impacts])
    ev = e[np.isfinite(e)]

    out = dict(
        interval=[args.t0, args.t1], video=calib.get('video'),
        n_frames=len(frames), fps=summary.get('fps'),
        valid_frac=float(np.mean(valid)) if len(valid) else None,
        n_absent=int(sum(1 for r in frames if r.get('source') == 'absent')),
        n_interp=int(sum(1 for r in frames if r.get('source') == 'interp')),
        first_valid_s=float(t[int(np.argmax(valid))]) if valid.any() else None,
        last_valid_s=float(t[len(valid) - 1 - int(np.argmax(valid[::-1]))]) if valid.any() else None,
        jump_p95_px=float(np.percentile(jumps, 95)) if jumps else None,
        jump_max_px=float(np.max(jumps)) if jumps else None,
        n_impacts=len(impacts),
        impact_rate_video_hz=(len(impacts) / (t[-1] - t[0])) if len(t) > 1 else None,
        n_e_valid=int(len(ev)),
        e_median=float(np.median(ev)) if len(ev) else None,
        e_min=float(np.min(ev)) if len(ev) else None,
        e_max=float(np.max(ev)) if len(ev) else None,
        n_flight_fits=len(fits),
        flight_rms_median_mm=float(np.median(rmss)) if len(rmss) else None,
        acc_video_median_mm_s2=a_med if np.isfinite(a_med) else None,
        acc_real_m_s2=float(a_real / 1000.0) if np.isfinite(a_real) else None,
        ratio_to_g=float(abs(a_real) / 9810.0) if np.isfinite(a_real) else None,
        k_traj=k_traj,
        table_period_video_s=float(np.median(periods)) if len(periods) else None,
        table_freq_real_hz=float(k / np.median(periods)) if len(periods) else None,
        table_stroke_median_mm=float(np.median(strokes)) if strokes else None,
        table_stroke_max_mm=float(np.max(strokes)) if strokes else None,
        ball_y_range_px=float(np.nanmax(yb) - np.nanmin(yb)) if valid.any() else None,
    )
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    print('записано', args.out)


if __name__ == '__main__':
    main()
