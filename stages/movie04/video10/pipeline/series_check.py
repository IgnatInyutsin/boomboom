#!/usr/bin/env python3
"""Серии ударов, повторяющихся примерно через один период стола.

Метод movie02_exp, адаптированный к измерениям movie03:
  * локальный период стола — по переходам z_table снизу вверх через
    среднее (между кадрами, линейная интерполяция);
  * для каждой пары соседних ударов отношение dt / T_local;
  * фаза удара — из measurements.csv (phase_deg);
  * серия: >= min_impacts ударов, |dt/T-1| <= period_tol на каждом
    интервале, максимальное отклонение фазы от кругового среднего
    <= phase_tol;
  * near-miss: период в допуске, фаза 20..near-phase-max.
"""
import argparse
import csv
import json
import math
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

EPS = 1e-9


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return float(s) if s not in ('', None) else np.nan
    except (TypeError, ValueError):
        return np.nan


def write_csv(path, rows, fields=None):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if not rows:
        with open(path, 'w') as f:
            f.write('')
        return
    fields = fields or list(rows[0].keys())
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def circ(angles):
    if not len(angles):
        return np.nan, np.nan, np.nan
    a = np.asarray(angles, float)
    z = np.exp(1j * np.radians(a))
    m = z.mean()
    R = min(max(abs(m), 1e-15), 1.0)
    mean = math.degrees(math.atan2(m.imag, m.real)) % 360.0
    dev = ((a - mean + 180.0) % 360.0) - 180.0
    circ_std = math.degrees(math.sqrt(-2.0 * math.log(R))) if R < 1.0 else 0.0
    return mean, float(np.max(np.abs(dev))), circ_std


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--calib', required=True)
    ap.add_argument('--measurements', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--tag', default='')
    ap.add_argument('--slow-motion', type=float, default=16.0)
    ap.add_argument('--min-impacts', type=int, default=4)
    ap.add_argument('--period-tol', type=float, default=0.10)
    ap.add_argument('--phase-tol', type=float, default=20.0)
    ap.add_argument('--near-phase-max', type=float, default=25.0)
    args = ap.parse_args()

    os.makedirs(os.path.join(os.path.abspath(args.outdir), 'cad'), exist_ok=True)
    os.makedirs(os.path.join(os.path.abspath(args.outdir), 'fig'), exist_ok=True)
    os.makedirs(os.path.join(os.path.abspath(args.outdir), 'pic'), exist_ok=True)
    sfx = f'_{args.tag}' if args.tag else ''
    cad = os.path.join(os.path.abspath(args.outdir), 'cad')
    figdir = os.path.join(os.path.abspath(args.outdir), 'fig')

    calib = json.load(open(args.calib))
    rows = load(args.measurements)
    frames = [r for r in rows if r.get('row_type') == 'frame']
    impacts = [r for r in rows if r.get('row_type') == 'impact']
    n = len(impacts)

    # локальный период стола по переходам снизу вверх
    t = np.array([num(r['t_video']) for r in frames])
    z = np.array([num(r['z_table_mm']) for r in frames])
    base = float(calib.get('table_period_s', np.nan))
    periods = []
    crossings = []
    if len(t) > 3:
        zc = z - np.nanmean(z)
        for i in range(1, len(t)):
            if np.isfinite(zc[i - 1]) and np.isfinite(zc[i]) and zc[i - 1] < 0 <= zc[i]:
                den = zc[i] - zc[i - 1]
                fr = (-zc[i - 1] / den) if abs(den) > 1e-9 else 0.0
                crossings.append(float(t[i - 1] + fr * (t[i] - t[i - 1])))
        periods = list(np.diff(crossings)) if len(crossings) > 1 else []
    if periods:
        base = float(np.median(periods))

    def local_period(a, b):
        """Средний период стола на интервале удара a..b."""
        if not periods:
            return base
        ta, tb = num(a['t_video']), num(b['t_video'])
        cs = [c for c in crossings if ta <= c <= tb]
        if len(cs) >= 2:
            return float(np.mean(np.diff(cs)))
        # иначе — период, ближайший к середине интервала
        mids = [0.5 * (crossings[k] + crossings[k + 1]) for k in range(len(periods))]
        if not mids:
            return base
        j = int(np.argmin(np.abs(np.array(mids) - 0.5 * (ta + tb))))
        return periods[j]

    # таблица интервалов между соседними ударами
    intervals = []
    for k in range(n - 1):
        a, b = impacts[k], impacts[k + 1]
        dt = num(b['t_video']) - num(a['t_video'])
        T = local_period(a, b)
        ratio = dt / T if T and np.isfinite(T) and T > 1e-9 else np.nan
        intervals.append(dict(k=k, dt=dt, T=T, ratio=ratio,
                              valid=bool(np.isfinite(ratio) and abs(ratio - 1.0) <= args.period_tol + EPS)))
    int_ok = [iv['valid'] for iv in intervals]

    def win(i, j):
        """Статистика окна ударов i..j (включительно)."""
        if j - i + 1 < args.min_impacts:
            return None
        if not all(int_ok[i:j]):
            return None
        ph = [num(impacts[k]['phase_deg']) for k in range(i, j + 1)]
        if not all(np.isfinite(ph)):
            return None
        mean, maxdev, cstd = circ(ph)
        ratios = np.array([intervals[k]['ratio'] for k in range(i, j)])
        Ts = np.array([intervals[k]['T'] for k in range(i, j)])
        return dict(i=i, j=j, size=j - i + 1, phase_mean=mean, phase_max_dev=maxdev,
                    phase_std=cstd, ratio_mean=float(np.mean(ratios)),
                    ratio_std=float(np.std(ratios)),
                    period_mean=float(np.mean(Ts)),
                    t0=num(impacts[i]['t_video']), t1=num(impacts[j]['t_video']))

    period_windows = []
    for i in range(n):
        for j in range(i + args.min_impacts - 1, n):
            w = win(i, j)
            if w is not None:
                period_windows.append(w)

    passing = [w for w in period_windows if w['phase_max_dev'] <= args.phase_tol + EPS]
    near = [w for w in period_windows
            if args.phase_tol + EPS < w['phase_max_dev'] <= args.near_phase_max + EPS]

    def maximal(windows):
        out = []
        for w in windows:
            if any((o['i'] <= w['i'] and o['j'] >= w['j'] and
                    (o['i'] < w['i'] or o['j'] > w['j'])) for o in windows):
                continue
            out.append(w)
        return out

    maximal_pass = sorted(maximal(passing),
                          key=lambda w: (-w['size'], w['phase_max_dev'], w['ratio_std']))
    maximal_near = sorted(maximal(near),
                          key=lambda w: (-w['size'], w['phase_max_dev'], w['ratio_std']))

    selected = []
    used = set()
    for w in maximal_pass:
        ids = set(range(w['i'], w['j'] + 1))
        if ids & used:
            continue
        used |= ids
        selected.append(w)

    def impact_rows(w, sid):
        out = []
        for k in range(w['i'], w['j'] + 1):
            im = impacts[k]
            out.append(dict(series_id=sid, impact_id=im.get('impact_id') or im.get('id'),
                            idx=k + 1, t_video=num(im['t_video']),
                            t_real=num(im.get('t_real', np.nan)),
                            phase_deg=num(im['phase_deg']),
                            e=num(im.get('e', np.nan)),
                            z_table_mm=num(im.get('z_table_mm', np.nan)),
                            ratio_to_prev=(round(intervals[k - 1]['ratio'], 5) if k > w['i'] else '')))
        return out

    series_rows = []
    series_imp = []
    for rank, w in enumerate(selected, 1):
        series_rows.append(dict(
            series_id=rank, impact_from=impacts[w['i']].get('impact_id') or w['i'] + 1,
            impact_to=impacts[w['j']].get('impact_id') or w['j'] + 1,
            n_impacts=w['size'],
            t0_video=round(w['t0'], 4), t1_video=round(w['t1'], 4),
            period_video_s=round(w['period_mean'], 5),
            period_real_s=round(w['period_mean'] / args.slow_motion, 6),
            freq_real_hz=round(args.slow_motion / w['period_mean'], 4),
            ratio_mean=round(w['ratio_mean'], 5), ratio_std=round(w['ratio_std'], 5),
            phase_mean_deg=round(w['phase_mean'], 2),
            phase_max_dev_deg=round(w['phase_max_dev'], 2),
            phase_std_deg=round(w['phase_std'], 2)))
        series_imp.extend(impact_rows(w, rank))

    # near-miss — только если не пересекается с выбранными
    near_rows = []
    for w in maximal_near:
        ids = set(range(w['i'], w['j'] + 1))
        if ids & used:
            continue
        near_rows.append(dict(
            impact_from=impacts[w['i']].get('impact_id') or w['i'] + 1,
            impact_to=impacts[w['j']].get('impact_id') or w['j'] + 1,
            n_impacts=w['size'], t0_video=round(w['t0'], 4), t1_video=round(w['t1'], 4),
            period_video_s=round(w['period_mean'], 5),
            ratio_mean=round(w['ratio_mean'], 5),
            phase_mean_deg=round(w['phase_mean'], 2),
            phase_max_dev_deg=round(w['phase_max_dev'], 2)))

    write_csv(os.path.join(cad, f'series{sfx}.csv'), series_rows)
    write_csv(os.path.join(cad, f'series_impacts{sfx}.csv'), series_imp)
    write_csv(os.path.join(cad, f'series_candidates{sfx}.csv'),
              [dict(impact_from=impacts[w['i']].get('impact_id') or w['i'] + 1,
                    impact_to=impacts[w['j']].get('impact_id') or w['j'] + 1,
                    n_impacts=w['size'], phase_mean_deg=round(w['phase_mean'], 2),
                    phase_max_dev_deg=round(w['phase_max_dev'], 2),
                    ratio_mean=round(w['ratio_mean'], 5),
                    ratio_std=round(w['ratio_std'], 5))
               for w in maximal_pass])
    write_csv(os.path.join(cad, f'near_miss{sfx}.csv'), near_rows)

    runs = 0
    prev = False
    for ok_i in int_ok:
        if ok_i and not prev:
            runs += 1
        prev = ok_i
    summary = dict(
        video=calib.get('video'), window=[calib.get('t0'), calib.get('t1')],
        slow_motion=args.slow_motion,
        min_impacts=args.min_impacts, period_tol=args.period_tol,
        phase_tol=args.phase_tol, near_phase_max=args.near_phase_max,
        impact_count=n, interval_count=max(0, n - 1),
        period_valid_intervals=int(sum(int_ok)),
        period_runs=runs,
        candidate_windows=len(maximal_pass),
        selected_series=len(series_rows),
        near_miss_series=len(near_rows),
        table_period_video_s=base,
        table_freq_real_hz=args.slow_motion / base if base and np.isfinite(base) else None,
        series=series_rows)
    with open(os.path.join(cad, f'series_summary{sfx}.json'), 'w') as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)

    # ------------------------------------------------------------- график
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), sharex=False)
    ax = axes[0]
    tf = np.array([num(r['t_video']) for r in frames])
    gap = np.array([num(r.get('gap_mm', np.nan)) for r in frames])
    ax.plot(tf, gap, lw=0.8, color='#1f6fd1', label='зазор, мм')
    ti = np.array([num(r['t_video']) for r in impacts]) if n else np.array([])
    if n:
        ax.scatter(ti, np.zeros(n), s=18, color='#333', zorder=4, label='удары')
    for rank, w in enumerate(selected, 1):
        ax.axvspan(w['t0'], w['t1'], color=f'C{rank % 10}', alpha=0.12)
        ax.text(w['t0'], ax.get_ylim()[1] * 0.92, f'S{rank}', fontsize=8)
    ax.set_ylabel('зазор, мм')
    ax.set_xlabel('время видео, с')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    ax.set_title(f"{calib.get('video')}: серии ударов через период стола "
                 f"(выбрано {len(series_rows)}; near-miss {len(near_rows)})", fontsize=10)

    ax = axes[1]
    ids = np.arange(1, n + 1)
    ph = np.array([num(r['phase_deg']) for r in impacts])
    sel_ids = set()
    for w in selected:
        sel_ids |= set(range(w['i'] + 1, w['j'] + 2))
    if n:
        ax.scatter(ids, ph, s=16, color='#999', label='удары')
        if sel_ids:
            m = np.array([k in sel_ids for k in ids])
            ax.scatter(ids[m], ph[m], s=24, color='#d62728', zorder=4,
                       label='в сериях')
        for w in selected:
            ax.axhspan(w['phase_mean'] - args.phase_tol, w['phase_mean'] + args.phase_tol,
                       color='#d62728', alpha=0.05)
    ax.set_xlabel('номер удара')
    ax.set_ylabel('фаза удара, °')
    ax.set_ylim(-5, 365)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, f'series{sfx}.svg'))
    fig.savefig(os.path.join(os.path.join(os.path.abspath(args.outdir), 'pic'),
                             f'series{sfx}.png'), dpi=140)
    plt.close(fig)

    print(f'ударов {n}; интервалов в допуске {sum(int_ok)}; '
          f'окон-кандидатов {len(maximal_pass)}; выбрано серий {len(series_rows)}; '
          f'near-miss {len(near_rows)}')
    print('записано', os.path.join(cad, f'series{sfx}.csv'))
    print('записано', os.path.join(figdir, f'series{sfx}.svg'))


if __name__ == '__main__':
    main()
