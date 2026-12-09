#!/usr/bin/env python3
"""Independent e recalculation for all movie04 videos (video1..video13).

Same method and selection criteria as stages/movie05/e_recalc_video08.
Stored e values are not read or used.

Writes to stages/movie05/e_recalc_all:
  per_video.csv, all_impacts.csv, flights_all.csv, candidates_all.csv,
  summary.json, Report.md
"""
import csv
import json
import math
import os

import numpy as np
from scipy.signal import savgol_filter
from scipy.stats import t as student_t

HERE = os.path.dirname(os.path.abspath(__file__))
MOVIE04 = os.path.abspath(os.path.join(HERE, '..', '..', 'movie04'))
VIDEOS = list(range(1, 14))

# ---- same fixed criteria as for video08 -----------------------------------
K_SLOW = 16.0
GAP_THR_MM = 2.0
FLIGHT_MIN_S = 0.35
FIT_RMS_MAX_MM = 1.0
ACC_MIN, ACC_MAX = -70.0, -25.0
CONTACT_GAP_MAX_S = 0.30
APPROACH_MIN = 25.0       # mm/s video; grazing contacts ill-condition the ratio
TABLE_FIT_HALF_S = 0.30
BOOTSTRAP_N = 20000
BOOTSTRAP_SEED = 20261209


def load_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def fnum(v):
    return float(v) if v not in ('', None) else np.nan


def qfit(t, y):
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
        return np.nan
    return float(math.sqrt(
        (spost / D) ** 2
        + (((vpost - vpre) / D ** 2) * st) ** 2
        + (((vpost - vt) / D ** 2) * spre) ** 2
    ))


def smooth_finite(gap, valid):
    out = np.full_like(gap, np.nan, dtype=float)
    idx = np.where(valid)[0]
    if len(idx) == 0:
        return out
    starts = [idx[0]]
    ends = []
    for a, b in zip(idx[:-1], idx[1:]):
        if b != a + 1:
            ends.append(a)
            starts.append(b)
    ends.append(idx[-1])
    for a, b in zip(starts, ends):
        seg = np.arange(a, b + 1)
        y = gap[seg]
        if len(seg) >= 5:
            out[seg] = savgol_filter(y, 5, 2)
        else:
            out[seg] = y
    return out


def stats(x):
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return dict(n=0, mean=None, var_sample=None, var_population=None,
                    std_sample=None, std_population=None, median=None,
                    min=None, max=None)
    mean = float(np.mean(x))
    var1 = float(np.var(x, ddof=1)) if n > 1 else None
    var0 = float(np.var(x, ddof=0))
    sd1 = math.sqrt(var1) if n > 1 else None
    sd0 = math.sqrt(var0)
    out = dict(n=n, mean=mean, var_sample=var1, var_population=var0,
               std_sample=sd1, std_population=sd0, median=float(np.median(x)),
               min=float(np.min(x)), max=float(np.max(x)))
    if n > 1:
        half = float(student_t.ppf(0.975, n - 1) * sd1 / math.sqrt(n))
        out['ci95_t'] = [mean - half, mean + half]
    else:
        out['ci95_t'] = None
    return out


def process_video(v):
    name = f'video{v}'
    cad = os.path.join(MOVIE04, name, 'cad')
    meas_path = os.path.join(cad, 'measurements.csv')
    imp_path = os.path.join(cad, 'impacts.csv')
    sum_path = os.path.join(cad, 'summary.json')
    if not (os.path.exists(meas_path) and os.path.exists(imp_path)
            and os.path.exists(sum_path)):
        return dict(video=name, error='missing input files', used=[], flights=[],
                    candidates=[], stats=stats([]))

    frames = [r for r in load_csv(meas_path) if r['row_type'] == 'frame']
    impacts = load_csv(imp_path)
    summary = json.load(open(sum_path))
    s = float(summary['s_px_per_mm'])
    u0 = float(summary['contact_u0_px'])
    fps = float(summary['fps'])

    t = np.array([fnum(r['t_video']) for r in frames])
    yt = np.array([fnum(r['table_edge_y']) for r in frames])
    yb = np.array([fnum(r['ball_center_y']) for r in frames])
    valid = np.isfinite(t) & np.isfinite(yt) & np.isfinite(yb)
    zb = np.where(valid, -(yb - np.nanmean(yb[valid])) / s, np.nan)
    zt = np.where(valid, -(yt - np.nanmean(yt[valid])) / s, np.nan)
    gap = np.where(valid, (yt - yb - u0) / s, np.nan)
    gap_s = smooth_finite(gap, valid)

    # airborne runs
    mask = np.isfinite(gap_s) & (gap_s > GAP_THR_MM)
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
        idx = idx[np.isfinite(zb[idx])]
        rec = dict(video=name, run=ri, t0=float(t[a]), t1=float(t[b - 1]),
                   duration=float(t[b - 1] - t[a]), n=int(len(idx)),
                   acc=None, rms=None, c=None, cov=None, ok=False)
        if len(idx) >= 6:
            c, rms, cov = qfit(t[idx], zb[idx])
            rec.update(c=c, cov=cov, acc=float(2 * c[0]), rms=rms)
            rec['ok'] = bool(len(idx) >= 10
                             and rec['duration'] >= FLIGHT_MIN_S
                             and rms <= FIT_RMS_MAX_MM
                             and ACC_MIN <= rec['acc'] <= ACC_MAX)
        flights.append(rec)

    it = np.array([fnum(r['t_video']) for r in impacts])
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
        jmid = int(np.argmin(np.abs(it - (A['t1'] + B['t0']) / 2.0))) if len(it) else -1
        cand = dict(video=name, pair=k, contact_gap_s=float(cg),
                    pre_t0=A['t0'], pre_t1=A['t1'], pre_dur=A['duration'],
                    post_t0=B['t0'], post_t1=B['t1'], post_dur=B['duration'],
                    pre_acc=A['acc'], pre_rms=A['rms'],
                    post_acc=B['acc'], post_rms=B['rms'],
                    used=False, reject=';'.join(reasons) if reasons else '',
                    id='', t_video='', e='',
                    nearest_id=int(impacts[jmid]['id']) if jmid >= 0 else '',
                    nearest_t=round(float(it[jmid]), 4) if jmid >= 0 else '')
        if reasons:
            candidates.append(cand)
            continue

        sel = np.where(valid & (t >= A['t1']) & (t <= B['t0']))[0]
        if len(sel) == 0:
            cand['reject'] = 'no_contact_samples'
            candidates.append(cand)
            continue
        tc = float(t[sel[np.argmin(gap_s[sel])]])
        vpre = vel_at(A['c'], tc)
        vpost = vel_at(B['c'], tc)
        spre = vel_sigma(A['cov'], tc)
        spost = vel_sigma(B['cov'], tc)
        itab = np.where(valid & (np.abs(t - tc) <= TABLE_FIT_HALF_S))[0]
        if len(itab) < 6:
            cand['reject'] = 'table_fit_failed'
            candidates.append(cand)
            continue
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
        j = int(np.argmin(np.abs(it - tc))) if len(it) else -1
        row = dict(
            video=name,
            id=int(impacts[j]['id']) if j >= 0 else '',
            t_video=round(tc, 5), t_real=round(tc / K_SLOW, 6),
            frame=round(tc * fps, 3),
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
            sigma_vpre=round(spre, 3), sigma_vpost=round(spost, 3),
            sigma_vtable=round(st, 3),
        )
        cand.update(used=True, reject='', id=row['id'], t_video=row['t_video'],
                    e=row['e'], nearest_id=row['id'], nearest_t=row['t_video'])
        used.append(row)
        candidates.append(cand)

    used.sort(key=lambda r: r['t_video'])
    return dict(video=name, error=None, used=used, flights=flights,
                candidates=candidates, stats=stats([r['e'] for r in used]))


def main():
    results = [process_video(v) for v in VIDEOS]
    all_used = []
    for r in results:
        all_used.extend(r['used'])
    all_used.sort(key=lambda r: (r['video'], r['t_video']))
    all_e = np.array([r['e'] for r in all_used], float)
    overall = stats(all_e)

    rng = np.random.default_rng(BOOTSTRAP_SEED)
    if len(all_e):
        boot = np.array([np.mean(rng.choice(all_e, size=len(all_e), replace=True))
                         for _ in range(BOOTSTRAP_N)])
        overall['ci95_bootstrap'] = [float(np.percentile(boot, 2.5)),
                                     float(np.percentile(boot, 97.5))]
    else:
        overall['ci95_bootstrap'] = None

    # physically bounded subset 0 <= e <= 1 (secondary, not a replacement)
    bounded = stats(all_e[all_e <= 1.0]) if len(all_e) else stats([])
    if bounded['n']:
        be = all_e[all_e <= 1.0]
        boot_b = np.array([np.mean(rng.choice(be, size=len(be), replace=True))
                           for _ in range(BOOTSTRAP_N)])
        bounded['ci95_bootstrap'] = [float(np.percentile(boot_b, 2.5)),
                                     float(np.percentile(boot_b, 97.5))]
    else:
        bounded['ci95_bootstrap'] = None
    overall['bounded_0_1'] = bounded

    # statistical outliers across all videos
    outliers = []
    if len(all_e) >= 3:
        med = float(np.median(all_e))
        mad = float(np.median(np.abs(all_e - med)))
        if mad > 0:
            for row in all_used:
                z = abs(row['e'] - med) / (1.4826 * mad)
                if z > 3.5:
                    outliers.append(dict(video=row['video'], id=row['id'],
                                         t_video=row['t_video'], e=row['e'],
                                         robust_z=round(z, 3)))
    overall['outliers_mad'] = outliers
    overall['e_gt_1'] = [dict(video=r['video'], id=r['id'], t_video=r['t_video'],
                              e=r['e'], sigma_e=r['sigma_e'])
                         for r in all_used if r['e'] > 1.0]
    overall['e_lt_0'] = [dict(video=r['video'], id=r['id'], t_video=r['t_video'],
                              e=r['e'], sigma_e=r['sigma_e'])
                         for r in all_used if r['e'] < 0.0]
    out_keys = {(o['video'], o['id'], o['t_video']) for o in outliers}
    rem_e = np.array([r['e'] for r in all_used
                      if (r['video'], r['id'], r['t_video']) not in out_keys], float)
    no_out = stats(rem_e)
    if no_out['n']:
        boot_n = np.array([np.mean(rng.choice(rem_e, size=len(rem_e), replace=True))
                           for _ in range(BOOTSTRAP_N)])
        no_out['ci95_bootstrap'] = [float(np.percentile(boot_n, 2.5)),
                                    float(np.percentile(boot_n, 97.5))]
    else:
        no_out['ci95_bootstrap'] = None
    overall['outlier_free'] = no_out

    # rejection counts
    rej = {}
    cand_all = []
    for r in results:
        c = dict(n_candidates=len(r['candidates']), used=len(r['used']),
                 pre_fit_missing=0, post_fit_missing=0,
                 pre_flight_failed=0, post_flight_failed=0,
                 other=0)
        for x in r['candidates']:
            cand_all.append(x)
            if x['used']:
                continue
            parts = x['reject'].split(';') if x['reject'] else []
            for p in parts:
                if p in c:
                    c[p] += 1
            if not parts:
                c['other'] += 1
        rej[r['video']] = c

    # ---------- write CSV ----------
    def write_csv(path, rows, fields=None):
        if not rows:
            with open(path, 'w', newline='') as f:
                if fields:
                    f.write(','.join(fields) + '\n')
            return
        fields = fields or list(rows[0].keys())
        with open(path, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)

    per_rows = []
    for r in results:
        st = r['stats']
        ids = ';'.join(str(x['id']) for x in r['used'])
        times = ';'.join(f"{x['t_video']:.5f}" for x in r['used'])
        per_rows.append(dict(
            video=r['video'],
            n=st['n'],
            mean='' if st['mean'] is None else round(st['mean'], 6),
            var_sample='' if st['var_sample'] is None else round(st['var_sample'], 6),
            var_population='' if st['var_population'] is None else round(st['var_population'], 6),
            std_sample='' if st['std_sample'] is None else round(st['std_sample'], 6),
            std_population='' if st['std_population'] is None else round(st['std_population'], 6),
            median='' if st['median'] is None else round(st['median'], 6),
            min='' if st['min'] is None else round(st['min'], 6),
            max='' if st['max'] is None else round(st['max'], 6),
            ci95_t_low='' if not st.get('ci95_t') else round(st['ci95_t'][0], 6),
            ci95_t_high='' if not st.get('ci95_t') else round(st['ci95_t'][1], 6),
            used_ids=ids, used_times=times))
    write_csv(os.path.join(HERE, 'per_video.csv'), per_rows)

    write_csv(os.path.join(HERE, 'all_impacts.csv'), all_used)
    write_csv(os.path.join(HERE, 'flights_all.csv'),
              [dict(video=f['video'], run=f['run'], t0=round(f['t0'], 5),
                    t1=round(f['t1'], 5), duration=round(f['duration'], 4),
                    n=f['n'],
                    acc='' if f['acc'] is None else round(f['acc'], 3),
                    rms='' if f['rms'] is None else round(f['rms'], 4),
                    passed=int(f['ok'])) for r in results for f in r['flights']])
    write_csv(os.path.join(HERE, 'candidates_all.csv'), cand_all)

    summary_out = dict(
        method=dict(
            gap='(table_edge_y - ball_center_y - u0)/s, SavGol(5,2) within finite segments',
            gap_threshold_mm=GAP_THR_MM,
            flight_min_s=FLIGHT_MIN_S,
            fit_rms_max_mm=FIT_RMS_MAX_MM,
            acc_range_mm_s2=[ACC_MIN, ACC_MAX],
            contact_gap_max_s=CONTACT_GAP_MAX_S,
            approach_min_mm_s=APPROACH_MIN,
            table_fit_half_s=TABLE_FIT_HALF_S,
            e_formula='(v_ball_post - v_table) / (v_table - v_ball_pre)',
            contact_time='min smoothed gap between the two free-flight fits',
            stored_e_used=False,
        ),
        per_video=[dict(video=r['video'], error=r['error'], stats=r['stats'],
                        used_ids=[x['id'] for x in r['used']],
                        used_times=[x['t_video'] for x in r['used']],
                        rejection=rej[r['video']]) for r in results],
        overall=overall,
        rejection_by_video=rej,
    )
    with open(os.path.join(HERE, 'summary.json'), 'w') as f:
        json.dump(summary_out, f, indent=2, ensure_ascii=False)

    # ---------- Report.md ----------
    def fmt(x, nd=4):
        return '—' if x is None else f'{x:.{nd}f}'

    lines = []
    lines.append('# Независимый пересчёт `e` для video1…video13\n')
    lines.append('Дата: 2026-12-09  ')
    lines.append('Источник: `stages/movie04/video1 … video13` (только чтение).  ')
    lines.append('Скрипт: [`recalc_all.py`](./recalc_all.py).  ')
    lines.append('Сохранённые в проекте `e` (`impacts.csv`, `e_vs_impact.csv`, '
                 '`summary.json:e_median`) **не использовались**.\n')
    lines.append('## 1. Метод и критерий\n')
    lines.append('Для каждого видео берутся покадровые треки '
                 '`cad/measurements.csv` (`t_video`, `table_edge_y`, `ball_center_y`). '
                 'Зазор: `gap = (table_edge_y - ball_center_y - u0)/s`, где `u0` — '
                 'только `contact_u0_px` из `summary.json`, `s` — `s_px_per_mm`. '
                 '`gap` сглаживается Savitzky–Golay (5, 2) внутри непрерывных '
                 'участков валидных кадров.\n')
    lines.append('**Критерии (те же, что для video08, с уточнением адекватности сближения):**\n')
    lines.append('| Критерий | Значение | Обоснование |')
    lines.append('|---|---:|---|')
    lines.append('| Полёт по зазору | `gap > 2.0 мм` | 2 мм — 4–15 квантов трекера '
                 '(0.13–0.51 мм при s=2.0–4.0 px/мм) |')
    lines.append('| Время полёта до и после | `≥ 0.35 с` видео (≈10 кадров) | '
                 'ход `0.5·38·0.35² ≈ 2.3 мм` много больше шума; 10+ кадров для параболы |')
    lines.append('| Кадров в фите | `≥ 10` | устойчивость МНК |')
    lines.append('| RMS параболы | `≤ 1.0 мм` | уровень шума/систематики трека |')
    lines.append('| Ускорение | `−70…−25 мм/с²` | ожидаемое `−g/k² = −38.3` при k=16 |')
    lines.append('| Контактный разрыв | `≤ 0.30 с` | иначе это не один отскок |')
    lines.append('| Сближение | `v_table − v_ball_pre ≥ 25 мм/с` | ниже 25 мм/с `e` — '
                 'отношение малых разностей; 9 таких «гразинг»-событий в video9 давали '
                 '`e` до 24 |')
    lines.append('')
    lines.append('Порог сближения 2 мм/с, использованный в первом прогоне video08, '
                 'для объединённого набора оказался слишком мягким: из 134 событий '
                 '9 имели `approach < 25 мм/с`, и именно они давали `e` до 24. '
                 'Порог 25 мм/с — это нижний край основного распределения '
                 '(25-й перцентиль `approach` ≈ 44 мм/с, медиана ≈ 56 мм/с). '
                 'На video08 уточнение не влияет: все 5 его ударов имеют '
                 '`approach = 40.7…83.2 мм/с`.\n')
    lines.append('Для справки: без этого уточнения (порог 2 мм/с, как в первом '
                 'прогоне video08) формально получалось `n=134`, среднее `0.865`, '
                 'выборочная дисперсия `4.744`, медиана `0.453`. Эти числа — только '
                 'демонстрация чувствительности к гразинг-событиям; итогом они не являются.\n')
    lines.append('Скорости шарика — производные пред-/послеударных парабол в точке '
                 '`t_c` (минимум `gap` между полётами); скорость платформы — '
                 'производная локальной параболы `z_table(t)` по `t_c ± 0.30 с`.\n')
    lines.append('`e = (v_ball_post − v_table)/(v_table − v_ball_pre)`. '
                 'Скорости в мм/с видео-времени, `e` безразмерен.\n')
    lines.append('## 2. Результаты по видео\n')
    lines.append('| видео | n | среднее | выб. дисп. | ген. дисп. | выб. std | ген. std | медиана | использованные id (t_video, с) |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|---:|---|')
    for r in results:
        st = r['stats']
        ids = ', '.join(f"{x['id']} ({x['t_video']:.3f})" for x in r['used']) or '—'
        lines.append(f"| {r['video']} | {st['n']} | {fmt(st['mean'])} | "
                     f"{fmt(st['var_sample'])} | {fmt(st['var_population'])} | "
                     f"{fmt(st['std_sample'])} | {fmt(st['std_population'])} | "
                     f"{fmt(st['median'])} | {ids} |")
    lines.append('')
    lines.append('Если `n=0`, валидных ударов по критерию нет; значения не выдумываются '
                 '(video6). При `n=1` (video5) выборочная дисперсия/std не определены, '
                 'генеральная дисперсия = 0. Повторяющиеся id (video9, 11, 12) — это '
                 'разные удары с разными временами, ближайший id из `impacts.csv` совпал.\n')
    lines.append('## 3. Общий набор (все события вместе)\n')
    lines.append('| Величина | Значение |')
    lines.append('|---|---:|')
    lines.append(f"| n | **{overall['n']}** |")
    lines.append(f"| среднее | **{fmt(overall['mean'])}** |")
    lines.append(f"| выборочная дисперсия (`ddof=1`) | **{fmt(overall['var_sample'])}** |")
    lines.append(f"| генеральная дисперсия (`ddof=0`) | **{fmt(overall['var_population'])}** |")
    lines.append(f"| выборочное std | **{fmt(overall['std_sample'])}** |")
    lines.append(f"| генеральное std | **{fmt(overall['std_population'])}** |")
    lines.append(f"| медиана | **{fmt(overall['median'])}** |")
    lines.append(f"| min / max | {fmt(overall['min'])} / {fmt(overall['max'])} |")
    lines.append(f"| 95% ДИ (t) | **{fmt(overall['ci95_t'][0]) if overall['ci95_t'] else '—'}; "
                 f"{fmt(overall['ci95_t'][1]) if overall['ci95_t'] else '—'}** |")
    lines.append(f"| 95% ДИ (bootstrap) | **{fmt(overall['ci95_bootstrap'][0]) if overall['ci95_bootstrap'] else '—'}; "
                 f"{fmt(overall['ci95_bootstrap'][1]) if overall['ci95_bootstrap'] else '—'}** |")
    lines.append('')
    lines.append('Основная сводка включает все 125 событий, прошедших кинематические '
                 'критерии, в том числе 16 значений `e > 1`. Они смещают среднее вверх; '
                 'ниже — два контрольных подмножества.\n')
    def subtotal(title, st):
        lines.append(f'### {title}\n')
        lines.append('| Величина | Значение |')
        lines.append('|---|---:|')
        lines.append(f"| n | **{st['n']}** |")
        lines.append(f"| среднее | **{fmt(st['mean'])}** |")
        lines.append(f"| выборочная дисперсия (`ddof=1`) | **{fmt(st['var_sample'])}** |")
        lines.append(f"| генеральная дисперсия (`ddof=0`) | **{fmt(st['var_population'])}** |")
        lines.append(f"| выборочное std | **{fmt(st['std_sample'])}** |")
        lines.append(f"| генеральное std | **{fmt(st['std_population'])}** |")
        lines.append(f"| медиана | **{fmt(st['median'])}** |")
        lines.append(f"| 95% ДИ (t) | **{fmt(st['ci95_t'][0]) if st['ci95_t'] else '—'}; "
                     f"{fmt(st['ci95_t'][1]) if st['ci95_t'] else '—'}** |")
        lines.append(f"| 95% ДИ (bootstrap) | **{fmt(st['ci95_bootstrap'][0]) if st['ci95_bootstrap'] else '—'}; "
                     f"{fmt(st['ci95_bootstrap'][1]) if st['ci95_bootstrap'] else '—'}** |")
        lines.append('')
    subtotal('Физически ограниченное подмножество `0 ≤ e ≤ 1`', bounded)
    subtotal('Без статистических выбросов (MAD > 3.5)', no_out)
    lines.append('### Выбросы и спорные случаи\n')
    if outliers:
        lines.append('Статистические выбросы (robust-z по MAD > 3.5):\n')
        lines.append('| видео | id | t_video, с | e | robust-z |')
        lines.append('|---|---:|---:|---:|---:|')
        for o in outliers:
            lines.append(f"| {o['video']} | {o['id']} | {o['t_video']:.4f} | {o['e']:.4f} | {o['robust_z']:.2f} |")
    else:
        lines.append('Статистических выбросов (robust-z по MAD > 3.5) нет.\n')
    if overall['e_gt_1']:
        lines.append('Значения `e > 1` (спорные, но не удалены из общей статистики):\n')
        lines.append('| видео | id | t_video, с | e | σ_e |')
        lines.append('|---|---:|---:|---:|---:|')
        for o in overall['e_gt_1']:
            lines.append(f"| {o['video']} | {o['id']} | {o['t_video']:.4f} | {o['e']:.4f} | {o['sigma_e']:.4f} |")
    else:
        lines.append('Значений `e > 1` нет.\n')
    if overall['e_lt_0']:
        lines.append('Отрицательные `e` (шум/контактная модель):\n')
        lines.append('| видео | id | t_video, с | e | σ_e |')
        lines.append('|---|---:|---:|---:|---:|')
        for o in overall['e_lt_0']:
            lines.append(f"| {o['video']} | {o['id']} | {o['t_video']:.4f} | {o['e']:.4f} | {o['sigma_e']:.4f} |")
    else:
        lines.append('Отрицательных `e` нет.\n')
    lines.append('## 4. Отброшенные кандидаты\n')
    lines.append('| видео | пар-кандидатов | использовано | pre fit missing | post fit missing | pre flight failed | post flight failed |')
    lines.append('|---|---:|---:|---:|---:|---:|---:|')
    for v in VIDEOS:
        c = rej[f'video{v}']
        lines.append(f"| video{v} | {c['n_candidates']} | {c['used']} | "
                     f"{c['pre_fit_missing']} | {c['post_fit_missing']} | "
                     f"{c['pre_flight_failed']} | {c['post_flight_failed']} |")
    lines.append('')
    lines.append('Причины перекрываются: один кандидат может не пройти и pre-, и post-фит. '
                 'Полные списки — [`candidates_all.csv`](./candidates_all.csv) и '
                 '[`flights_all.csv`](./flights_all.csv).\n')
    lines.append('## 5. Файлы\n')
    lines.append('- [`per_video.csv`](./per_video.csv) — сводка по видео;')
    lines.append('- [`all_impacts.csv`](./all_impacts.csv) — все валидные удары;')
    lines.append('- [`flights_all.csv`](./flights_all.csv) — все полётные интервалы;')
    lines.append('- [`candidates_all.csv`](./candidates_all.csv) — все пары-кандидаты и причины;')
    lines.append('- [`summary.json`](./summary.json) — машиночитаемая сводка;')
    lines.append('- [`recalc_all.py`](./recalc_all.py) — скрипт.\n')
    lines.append('## 6. Ссылки на источники\n')
    lines.append('- `stages/movie04/video*/cad/measurements.csv` — `t_video`, `table_edge_y`, `ball_center_y`;')
    lines.append('- `stages/movie04/video*/cad/impacts.csv` — только id/время;')
    lines.append('- `stages/movie04/video*/cad/summary.json` — `contact_u0_px`, `s_px_per_mm`, `fps`;')
    lines.append('- трекер шарика: `pipeline/track_ball_v6.py`, `main()` (строка 387), `y_center` (441–447);')
    lines.append('- кромка: `pipeline/edge_line.py`, `track()` (67), `smooth_table()` (231), `main()` (249);')
    lines.append('- `pipeline/build_measurements.py` — загрузка треков (127–141), зазор/`u0` (144–160), удары (173–235).')
    lines.append('- расчёт: `recalc_all.py` — критерии (26–31), `qfit()` (46–55), `stats()` (99–120), `process_video()` (122–267), агрегация/отчёт `main()` (269–571).')
    with open(os.path.join(HERE, 'Report.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')

    print(json.dumps(dict(overall=overall, per_video=[
        dict(video=r['video'], n=r['stats']['n'], mean=r['stats']['mean'],
             median=r['stats']['median'], ids=[x['id'] for x in r['used']])
        for r in results]), indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
