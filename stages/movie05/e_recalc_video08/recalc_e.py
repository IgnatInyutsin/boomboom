#!/usr/bin/env python3
"""Independent recalculation of the coefficient of restitution e for video08.

Reads only raw/primary tracking products from stages/movie04/video08:
  cad/measurements.csv  (frame-wise table edge y and ball centre y)
  cad/ball.csv          (ball radius / source, for reference)
  cad/impacts.csv       (impact ids and times, only for labelling)
  cad/summary.json      (only contact_u0_px, i.e. the gap zero offset)

Writes all results next to this script:
  flights_all.csv, candidates.csv, impacts_used.csv, summary.json, Report.md

The stored e values (cad/e_vs_impact.csv, impacts.csv:e, summary.json:e_median)
are NOT used anywhere.
"""
import csv
import json
import math
import os
import sys

import numpy as np
from scipy.signal import savgol_filter
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.abspath(os.path.join(HERE, '..', '..', 'movie04', 'video8'))
CAD = os.path.join(VID, 'cad')

# ---- fixed, pre-declared selection criteria -------------------------------
S_PX_PER_MM = 3.9          # ball scale, cad/summary.json
K_SLOW = 16.0              # declared video slow-motion factor
GAP_THR_MM = 2.0           # free flight: smoothed ball-table gap > 2 mm
FLIGHT_MIN_S = 0.35        # "appreciable" flight: >= 10 frames at 29.33 fps
FIT_RMS_MAX_MM = 1.0       # quadratic fit residual
ACC_MIN, ACC_MAX = -70.0, -25.0   # mm/s^2 in video time (g_video ~ -38.3)
CONTACT_GAP_MAX_S = 0.30   # two flights belong to one rebound
APPROACH_MIN = 2.0         # mm/s video; reject non-impacts
TABLE_FIT_HALF_S = 0.30    # local table-edge quadratic half-window
BOOTSTRAP_N = 10000
BOOTSTRAP_SEED = 20261209


def load_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def fnum(v):
    return float(v) if v not in ('', None) else np.nan


def qfit(t, y):
    """Least-squares quadratic y = c0*t^2 + c1*t + c2."""
    X = np.vstack([t ** 2, t, np.ones(len(t))]).T
    coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ coef
    rms = float(np.sqrt(np.mean((y - pred) ** 2)))
    dof = max(len(t) - 3, 1)
    sigma2 = float(np.sum((y - pred) ** 2) / dof)
    cov = sigma2 * np.linalg.inv(X.T @ X)
    return coef, rms, cov


def vel_at(coef, tc):
    return float(2.0 * coef[0] * tc + coef[1])


def vel_sigma(cov, tc):
    g = np.array([2.0 * tc, 1.0, 0.0])
    return float(math.sqrt(max(g @ cov @ g, 0.0)))


def e_sigma(vpre, vpost, vt, spre, spost, st):
    D = vt - vpre
    if D <= 0:
        return float('nan')
    return float(math.sqrt(
        (spost / D) ** 2
        + (((vpost - vpre) / D ** 2) * st) ** 2
        + (((vpost - vt) / D ** 2) * spre) ** 2
    ))


def main():
    meas = load_csv(os.path.join(CAD, 'measurements.csv'))
    frames = [r for r in meas if r['row_type'] == 'frame']
    impacts = load_csv(os.path.join(CAD, 'impacts.csv'))
    summary = json.load(open(os.path.join(CAD, 'summary.json')))

    t = np.array([fnum(r['t_video']) for r in frames])
    yt = np.array([fnum(r['table_edge_y']) for r in frames])
    yb = np.array([fnum(r['ball_center_y']) for r in frames])
    src = np.array([r['source'] for r in frames])
    u0 = float(summary['contact_u0_px'])

    zt = -(yt - np.nanmean(yt)) / S_PX_PER_MM
    zb = -(yb - np.nanmean(yb)) / S_PX_PER_MM
    gap = (yt - yb - u0) / S_PX_PER_MM
    gap_s = savgol_filter(gap, 5, 2)

    # ---- contiguous airborne runs (gap > 2 mm) ---------------------------
    mask = gap_s > GAP_THR_MM
    runs = []
    i, n = 0, len(t)
    while i < n:
        if not mask[i]:
            i += 1
            continue
        j = i
        while j < n and mask[j]:
            j += 1
        runs.append((i, j))
        i = j

    flights = []
    for ri, (a, b) in enumerate(runs):
        idx = np.arange(a, b)
        rec = dict(run=ri, i0=int(a), i1=int(b - 1),
                   t0=float(t[a]), t1=float(t[b - 1]),
                   duration=float(t[b - 1] - t[a]), n=int(len(idx)),
                   acc=np.nan, rms=np.nan, c=None, cov=None, ok=False)
        if len(idx) >= 6:
            c, rms, cov = qfit(t[idx], zb[idx])
            rec.update(c=c, cov=cov, acc=float(2 * c[0]), rms=rms)
            rec['ok'] = bool(
                len(idx) >= 10
                and rec['duration'] >= FLIGHT_MIN_S
                and rms <= FIT_RMS_MAX_MM
                and ACC_MIN <= rec['acc'] <= ACC_MAX
            )
        flights.append(rec)

    # ---- pair consecutive flights into rebounds --------------------------
    candidates = []
    used = []
    for k in range(len(flights) - 1):
        A, B = flights[k], flights[k + 1]
        cg = B['t0'] - A['t1']
        if not (0.0 <= cg <= CONTACT_GAP_MAX_S):
            continue
        reasons = []
        if A['c'] is None:
            reasons.append('pre_fit_missing')
        if B['c'] is None:
            reasons.append('post_fit_missing')
        if not A['ok']:
            reasons.append('pre_flight_failed')
        if not B['ok']:
            reasons.append('post_flight_failed')
        j_mid = int(np.argmin(np.abs(np.array([fnum(r['t_video']) for r in impacts])
                                    - (A['t1'] + B['t0']) / 2.0)))
        cand = dict(pair=k, contact_gap_s=float(cg),
                    pre_t0=A['t0'], pre_t1=A['t1'], pre_dur=A['duration'],
                    post_t0=B['t0'], post_t1=B['t1'], post_dur=B['duration'],
                    pre_acc=A['acc'], pre_rms=A['rms'],
                    post_acc=B['acc'], post_rms=B['rms'],
                    used=False, reject=';'.join(reasons) if reasons else '',
                    id='', t_video='', e='',
                    nearest_id=int(impacts[j_mid]['id']),
                    nearest_t=round(fnum(impacts[j_mid]['t_video']), 4))
        if reasons:
            candidates.append(cand)
            continue

        # contact time: minimum smoothed gap in the gap between the fits
        sel = np.where((t >= A['t1']) & (t <= B['t0']))[0]
        tc = float(t[sel[np.argmin(gap_s[sel])]]) if len(sel) else float((A['t1'] + B['t0']) / 2.0)

        vpre = vel_at(A['c'], tc)
        vpost = vel_at(B['c'], tc)
        spre = vel_sigma(A['cov'], tc)
        spost = vel_sigma(B['cov'], tc)
        itab = np.where(np.abs(t - tc) <= TABLE_FIT_HALF_S)[0]
        ct, rms_t, cov_t = qfit(t[itab], zt[itab])
        vt = vel_at(ct, tc)
        st = vel_sigma(cov_t, tc)
        approach = vt - vpre
        if approach <= APPROACH_MIN:
            cand['reject'] = 'no_approach'
            candidates.append(cand)
            continue
        e = (vpost - vt) / approach
        se = e_sigma(vpre, vpost, vt, spre, spost, st)
        j = int(np.argmin(np.abs(np.array([fnum(r['t_video']) for r in impacts]) - tc)))
        imp = impacts[j]
        row = dict(
            id=int(imp['id']), t_video=round(tc, 5),
            t_real=round(tc / K_SLOW, 6), frame=round(tc * float(summary['fps']), 3),
            flight_pre_s=round(A['duration'], 4),
            flight_post_s=round(B['duration'], 4),
            contact_gap_s=round(cg, 4),
            fit_pre_t0=round(A['t0'], 4), fit_pre_t1=round(A['t1'], 4),
            fit_post_t0=round(B['t0'], 4), fit_post_t1=round(B['t1'], 4),
            fit_pre_n=A['n'], fit_post_n=B['n'],
            acc_pre=round(A['acc'], 3), acc_post=round(B['acc'], 3),
            rms_pre=round(A['rms'], 4), rms_post=round(B['rms'], 4),
            v_ball_pre_video=round(vpre, 3), v_ball_post_video=round(vpost, 3),
            v_table_video=round(vt, 3),
            v_ball_pre_real=round(vpre * K_SLOW, 2),
            v_ball_post_real=round(vpost * K_SLOW, 2),
            v_table_real=round(vt * K_SLOW, 2),
            approach_video=round(approach, 3),
            e=round(e, 5), sigma_e=round(se, 5),
            sigma_vpre=round(spre, 3), sigma_vpost=round(spost, 3), sigma_vtable=round(st, 3),
        )
        cand.update(used=True, reject='', id=row['id'], t_video=row['t_video'], e=row['e'])
        used.append(row)
        candidates.append(cand)

    used.sort(key=lambda r: r['t_video'])
    es = np.array([r['e'] for r in used], float)
    n_used = len(es)

    def stats(x):
        x = np.asarray(x, float)
        n = len(x)
        if n == 0:
            return dict(n=0)
        mean = float(np.mean(x))
        var1 = float(np.var(x, ddof=1)) if n > 1 else float('nan')
        var0 = float(np.var(x, ddof=0))
        sd1 = math.sqrt(var1) if n > 1 else float('nan')
        sd0 = math.sqrt(var0)
        med = float(np.median(x))
        out = dict(n=n, mean=mean, var_sample=var1, var_population=var0,
                   std_sample=sd1, std_population=sd0, median=med,
                   min=float(np.min(x)), max=float(np.max(x)))
        if n > 1:
            half = float(student_t.ppf(0.975, n - 1) * sd1 / math.sqrt(n))
            out['ci95_t'] = [mean - half, mean + half]
        return out

    st_all = stats(es)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    boot = np.array([np.mean(rng.choice(es, size=n_used, replace=True))
                     for _ in range(BOOTSTRAP_N)]) if n_used else np.array([])
    if n_used:
        st_all['ci95_bootstrap'] = [float(np.percentile(boot, 2.5)),
                                    float(np.percentile(boot, 97.5))]
    st_all['outliers_mad'] = []
    if n_used >= 3:
        med = np.median(es)
        mad = np.median(np.abs(es - med))
        for r, e in zip(used, es):
            if mad > 0 and abs(e - med) / (1.4826 * mad) > 3.5:
                st_all['outliers_mad'].append(dict(id=r['id'], t_video=r['t_video'], e=e,
                                                  robust_z=abs(e - med) / (1.4826 * mad)))
    st_le1 = stats(es[es <= 1.0]) if n_used else dict(n=0)

    # ---- write tables ------------------------------------------------------
    def write_csv(name, rows):
        if not rows:
            open(os.path.join(HERE, name), 'w').close()
            return
        with open(os.path.join(HERE, name), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    flight_rows = []
    for r in flights:
        flight_rows.append(dict(
            run=r['run'], t0=round(r['t0'], 5), t1=round(r['t1'], 5),
            duration=round(r['duration'], 4), n=r['n'],
            acc=round(r['acc'], 3) if np.isfinite(r['acc']) else '',
            rms=round(r['rms'], 4) if np.isfinite(r['rms']) else '',
            passed=int(r['ok'])))
    write_csv('flights_all.csv', flight_rows)
    write_csv('candidates.csv', candidates)
    write_csv('impacts_used.csv', used)

    summary_out = dict(
        source_video='stages/movie04/video8',
        method=dict(
            gap='(table_edge_y - ball_center_y - u0)/3.9, SavGol(5,2)',
            u0_px=u0, gap_threshold_mm=GAP_THR_MM,
            flight_min_s=FLIGHT_MIN_S,
            fit_rms_max_mm=FIT_RMS_MAX_MM,
            acc_range_mm_s2=[ACC_MIN, ACC_MAX],
            contact_gap_max_s=CONTACT_GAP_MAX_S,
            approach_min_mm_s=APPROACH_MIN,
            table_fit_half_s=TABLE_FIT_HALF_S,
            e_formula='(v_ball_post - v_table) / (v_table - v_ball_pre)',
            contact_time='min smoothed gap between the two free-flight fits',
        ),
        used_ids=[r['id'] for r in used],
        used_times=[r['t_video'] for r in used],
        e_all=st_all,
        e_le_1=st_le1,
        per_impact=[dict(id=r['id'], t_video=r['t_video'], e=r['e'], sigma_e=r['sigma_e'],
                         flight_pre_s=r['flight_pre_s'], flight_post_s=r['flight_post_s'])
                    for r in used],
    )
    with open(os.path.join(HERE, 'summary.json'), 'w') as f:
        json.dump(summary_out, f, indent=2, ensure_ascii=False)

    print(json.dumps(summary_out, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
