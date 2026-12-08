#!/usr/bin/env python3
"""Контроль адекватности измерений методами ранних итераций.

Проверяются:
  * полнота и непрерывность трека (movie02/movie03);
  * параболичность свободного полёта и ускорение vs g/k² (movie02);
  * k_traj как диагностика (movie03);
  * самосогласованность масштаба px/мм;
  * замыкание зазора в ударах и число строк impact (movie02);
  * частота стола 5..15 Гц (требования устройства);
  * e (movie02/movie03);
  * серии ударов через 1T (movie02_exp);
  * замершие кадры и наличие размеченных кадров.

Выход: adequacy.json + fig/adequacy_<prefix>.svg.
"""
import argparse
import csv
import json
import math
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import Video  # noqa: E402

G = 9810.0


def load_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def load_json(path):
    with open(path) as f:
        return json.load(f)


def num(s):
    try:
        return float(s) if s not in ('', None) else np.nan
    except (TypeError, ValueError):
        return np.nan


def status_band(value, ok, warn):
    if not np.isfinite(value):
        return 'FAIL'
    lo_ok, hi_ok = ok
    lo_w, hi_w = warn
    if lo_ok <= value <= hi_ok:
        return 'OK'
    if lo_w <= value <= hi_w:
        return 'WARN'
    return 'FAIL'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True, help='папка видео')
    ap.add_argument('--prefix', default='', help='validate или пусто')
    ap.add_argument('--baseline', default=os.path.join(HERE, 'baseline.json'))
    ap.add_argument('--check-duplicates', action='store_true')
    args = ap.parse_args()

    root = os.path.abspath(args.dir)
    prefix = args.prefix
    data = os.path.join(root, 'cad', prefix) if prefix else os.path.join(root, 'cad')
    sfx = f'_{prefix}' if prefix else ''
    figdir = os.path.join(root, 'fig')
    picdir = os.path.join(root, 'pic')
    os.makedirs(figdir, exist_ok=True)

    calib = load_json(os.path.join(data, 'calib.json'))
    summary = load_json(os.path.join(data, 'summary.json'))
    analysis = load_json(os.path.join(data, 'analysis.json'))
    measurements = load_csv(os.path.join(data, 'measurements.csv'))
    impacts = load_csv(os.path.join(data, 'impacts.csv')) if os.path.exists(os.path.join(data, 'impacts.csv')) else []
    ball = load_csv(os.path.join(data, 'ball.csv')) if os.path.exists(os.path.join(data, 'ball.csv')) else []
    series_path = os.path.join(data, f'series_summary{sfx}.json')
    if not os.path.exists(series_path) and prefix:
        series_path = os.path.join(root, 'cad', f'series_summary_{prefix}.json')
    series = load_json(series_path) if os.path.exists(series_path) else {}

    base = load_json(args.baseline) if os.path.exists(args.baseline) else {}
    th = base.get('thresholds', {})
    frames = [r for r in measurements if r.get('row_type') == 'frame']
    imp_rows = [r for r in measurements if r.get('row_type') == 'impact']
    n = len(frames)
    r_px = float(calib.get('ball_r_px', np.nan))
    k = float(summary.get('slow_motion_k', calib.get('slow_motion_k', 16.0)))
    s = float(calib.get('s_px_per_mm', np.nan))
    checks = []

    def add(name, status, value, criterion, note=''):
        checks.append(dict(name=name, status=status, value=value,
                           criterion=criterion, note=note))

    # ---------------------------------------------------------- целостность
    ok_counts = (analysis.get('n_frames') == n == summary.get('n_frames'))
    add('целостность строк', 'OK' if ok_counts else 'FAIL',
        dict(frame_rows=n, measurement_impact_rows=len(imp_rows),
             impacts_csv=len(impacts), summary_n_frames=summary.get('n_frames'),
             analysis_n_frames=analysis.get('n_frames')),
        'число кадров и ударов совпадает во всех файлах',
        '' if ok_counts else 'несовпадение counts')

    t_imp = np.array([num(x['t_video']) for x in impacts]) if impacts else np.array([])
    sorted_ok = bool(len(t_imp) < 2 or np.all(np.diff(t_imp) > 0))
    gap_at_imp = np.array([num(x.get('gap_mm')) for x in imp_rows]) if imp_rows else np.array([])
    gap_ok = bool(len(gap_at_imp) == 0 or np.nanmax(np.abs(gap_at_imp)) < 0.05)
    add('удары: порядок и зазор', 'OK' if (sorted_ok and gap_ok) else 'FAIL',
        dict(sorted=sorted_ok, max_abs_gap_mm=float(np.nanmax(np.abs(gap_at_imp))) if len(gap_at_imp) else None),
        'времена возрастают, gap=0 в строках impact')

    # ---------------------------------------------------------- непрерывность
    jump_p95 = float(analysis.get('jump_p95_px', np.nan))
    jump_max = float(analysis.get('max_jump_px', np.nan))
    p95_r = jump_p95 / r_px if r_px else np.nan
    max_r = jump_max / r_px if r_px else np.nan
    st = 'OK'
    if not (np.isfinite(p95_r) and p95_r <= th.get('jump_p95_r', 1.5) and max_r <= th.get('jump_max_r', 3.5)):
        st = 'WARN' if np.isfinite(max_r) and max_r <= 6.0 else 'FAIL'
    add('непрерывность трека', st,
        dict(p95_jump_px=jump_p95, max_jump_px=jump_max, p95_over_r=p95_r, max_over_r=max_r),
        f'p95 <= {th.get("jump_p95_r", 1.5)}r, max <= {th.get("jump_max_r", 3.5)}r')

    valid_frac = float(summary.get('valid_frac', np.nan))
    absent = int(summary.get('n_absent', 0))
    interp = int(summary.get('n_interp', 0))
    cov_ok = th.get('coverage_warn', 0.3)
    cov_fail = th.get('coverage_fail', 0.05)
    st = 'OK' if valid_frac >= cov_ok else ('WARN' if valid_frac >= cov_fail else 'FAIL')
    add('покрытие шарика', st,
        dict(valid_frac=valid_frac, n_valid=int(summary.get('n_valid_ball', 0)),
             n_absent=absent, n_interp=interp, first_valid_s=summary.get('first_valid_s'),
             last_valid_s=summary.get('last_valid_s')),
        f'valid_frac >= {cov_ok}; ниже {cov_fail} — FAIL')

    # ---------------------------------------------------------- шарик над столом
    gap = np.array([num(r.get('gap_mm')) for r in frames], float)
    finite = np.isfinite(gap)
    frac_above = float(np.mean(gap[finite] > 2.0)) if finite.any() else np.nan
    gap_med = float(np.nanmedian(gap)) if finite.any() else np.nan
    best = cur = 0
    for g in gap:
        if np.isfinite(g) and g < 1.0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    tt = np.array([num(r.get('t_video')) for r in frames], float)
    dts = np.diff(tt)
    dt = float(np.median(dts)) if len(dts) else np.nan
    max_run_s = float(best * dt) if np.isfinite(dt) else np.nan
    if np.isfinite(frac_above) and frac_above >= 0.5 and max_run_s <= 2.0:
        st = 'OK'
    elif np.isfinite(frac_above) and frac_above >= 0.35 and max_run_s <= 3.0:
        st = 'WARN'
    else:
        st = 'FAIL'
    add('шарик выше платформы', st,
        dict(frac_above_2mm=frac_above, gap_median_mm=gap_med,
             max_contact_run_s=max_run_s),
        'доля кадров gap>2 мм >= 0.5; непрерывное касание <= 2 с')

    # ---------------------------------------------------------- физика полёта
    fits = summary.get('flight_fits') or []
    rms_med = float(np.nanmedian([f['rms'] for f in fits])) if fits else np.nan
    if fits:
        st = status_band(rms_med, (0, th.get('flight_rms_ok', 1.5)),
                         (0, th.get('flight_rms_warn', 2.5)))
    else:
        st = 'N/A'
    add('параболичность полёта', st,
        dict(n_flights=len(fits), rms_median_mm=rms_med,
             acc_range=[min((f['acc'] for f in fits), default=None),
                        max((f['acc'] for f in fits), default=None)]),
        f'RMS медиана <= {th.get("flight_rms_ok", 1.5)} мм (WARN до {th.get("flight_rms_warn", 2.5)})')

    a_video = float(summary.get('acc_video_median_mm_s2', np.nan))
    a_real = a_video * k * k if np.isfinite(a_video) else np.nan
    ratio = abs(a_real) / G if np.isfinite(a_real) else np.nan
    st = (status_band(ratio, tuple(th.get('gravity_ratio_ok', [0.75, 1.3])),
                      tuple(th.get('gravity_ratio_warn', [0.6, 1.6])))
          if np.isfinite(ratio) else 'N/A')
    add('ускорение полёта vs g', st,
        dict(acc_video_mm_s2=a_video, acc_real_mm_s2=a_real,
             ratio_to_g=ratio, k=k),
        f'|a_real|/g в {th.get("gravity_ratio_ok", [0.75, 1.3])}; '
        f'WARN до {th.get("gravity_ratio_warn", [0.6, 1.6])}')

    k_traj = summary.get('k_trajectory')
    k_ratio = float(k_traj) / k if k_traj else np.nan
    if not np.isfinite(k_ratio):
        st = 'N/A'
    elif abs(k_ratio - 1) <= th.get('k_traj_ok', 0.15):
        st = 'OK'
    elif abs(k_ratio - 1) <= th.get('k_traj_warn', 0.25):
        st = 'WARN'
    else:
        st = 'WARN'
    add('k_traj vs k', st, dict(k=k, k_traj=k_traj, ratio=k_ratio),
        f'|k_traj/k-1| <= {th.get("k_traj_ok", 0.15)}; WARN до {th.get("k_traj_warn", 0.25)}')

    # ---------------------------------------------------------- масштаб
    scale_ratio = G / abs(a_real) if np.isfinite(a_real) and a_real not in (0, None) else np.nan
    st = (status_band(scale_ratio, tuple(th.get('scale_ratio_ok', [0.75, 1.3])),
                      tuple(th.get('scale_ratio_warn', [0.6, 1.6])))
          if np.isfinite(scale_ratio) else 'N/A')
    add('масштаб: шарик vs g', st,
        dict(s_px_per_mm=s, ball_r_px=r_px,
             s_required_by_g=float(s * ratio) if np.isfinite(s) and np.isfinite(ratio) else None,
             ratio=scale_ratio),
        f'g/|a_real| в {th.get("scale_ratio_ok", [0.75, 1.3])}; '
        'вне — масштаб по видимому шарику сомнителен')

    # ---------------------------------------------------------- стол
    f_video = float(calib.get('table_freq_hz', np.nan))
    f_real = f_video * k if np.isfinite(f_video) else np.nan
    flow, fhigh = th.get('table_freq_hz', [5.0, 15.0])
    st = 'OK' if np.isfinite(f_real) and flow <= f_real <= fhigh else 'WARN'
    add('частота стола', st,
        dict(period_video_s=calib.get('table_period_s'), freq_video_hz=f_video,
             freq_real_hz=f_real, period_track_s=analysis.get('table_period_track_s')),
        f'реально {flow}..{fhigh} Гц при k={k:.1f}')
    per_diff = (abs(float(analysis.get('table_period_track_s', np.nan)) - float(calib.get('table_period_s', np.nan)))
                / float(calib.get('table_period_s', np.nan))
                if np.isfinite(analysis.get('table_period_track_s', np.nan)) else np.nan)
    add('период: калибровка vs трек', 'OK' if np.isfinite(per_diff) and per_diff <= 0.1 else 'WARN',
        dict(rel_diff=per_diff), 'расхождение <= 10 %')

    # ---------------------------------------------------------- удары и e
    e = np.array([num(x.get('e')) for x in impacts]) if impacts else np.array([])
    e_valid = e[np.isfinite(e)]
    e_med = float(np.nanmedian(e_valid)) if len(e_valid) else np.nan
    e_ok = th.get('e_median', [0.2, 0.9])
    if not impacts:
        st = 'N/A'
    else:
        st = 'OK' if np.isfinite(e_med) and e_ok[0] <= e_med <= e_ok[1] else 'WARN'
    add('e ударов', st,
        dict(n_impacts=len(impacts), n_e_valid=len(e_valid), e_median=e_med,
             e_min=float(np.nanmin(e_valid)) if len(e_valid) else None,
             e_max=float(np.nanmax(e_valid)) if len(e_valid) else None),
        f'медиана e в {e_ok}; e — при надёжных скоростях до/после')

    if len(t_imp) > 1:
        dt = np.diff(t_imp)
        add('интервалы ударов', 'OK',
            dict(median_s=float(np.median(dt)), min_s=float(dt.min()), max_s=float(dt.max()),
                 rate_video_hz=float(1.0 / np.median(dt))),
            'информационно')
    else:
        add('интервалы ударов', 'N/A', dict(), 'ударов меньше двух')

    # ---------------------------------------------------------- серии 1T
    n_series = int(series.get('selected_series', 0)) if series else 0
    n_near = int(series.get('near_miss_series', 0)) if series else 0
    if len(impacts) < th.get('series_min_impacts', 4):
        add('серии через 1T', 'N/A',
            dict(impact_count=len(impacts)),
            f'нужно >= {th.get("series_min_impacts", 4)} ударов', 'серии не считаются')
    else:
        st = 'OK' if n_series > 0 else 'WARN'
        add('серии через 1T', st,
            dict(selected_series=n_series, near_miss=n_near,
                 valid_intervals=series.get('period_valid_intervals'),
                 impact_count=series.get('impact_count')),
            f">= {th.get('series_min_impacts', 4)} ударов, dt/T ±10 %, фаза ±20°; наличие серий желательно")

    # ---------------------------------------------------------- замирания
    if args.check_duplicates:
        video_path = calib.get('video_path')
        t0, t1 = float(calib.get('t0', 0.0)), float(calib.get('t1', np.nan))
        dup = 0
        prev = None
        if video_path and os.path.exists(video_path) and np.isfinite(t1):
            vid = Video(video_path)
            for _, _, g in vid.frames(t0, min(t1, t0 + 20.0), 1):
                small = g[::8, ::8].astype(np.int16)
                if prev is not None and np.mean(np.abs(small - prev)) < 0.5:
                    dup += 1
                prev = small
        add('замершие кадры', 'OK' if dup == 0 else 'WARN',
            dict(freeze_pairs=dup), '0 — OK; повторы учитываются как замирания')

    # ---------------------------------------------------------- визуальные
    labels_need = ['start', 'mid', 'end'] + (['impact'] if impacts else [])
    need = [f'track{sfx}_{x}.png' for x in labels_need]
    have = [x for x in need if os.path.exists(os.path.join(picdir, x))]
    add('размеченные кадры', 'OK' if len(have) == len(need) else 'WARN',
        dict(found=have, expected=need), '4 кадра: start/mid/end/impact')

    # ---------------------------------------------------------- итог
    order = {'FAIL': 2, 'WARN': 1, 'OK': 0, 'N/A': -1}
    worst = max((order.get(c['status'], 0) for c in checks), default=0)
    overall = {2: 'FAIL', 1: 'WARN', 0: 'OK'}.get(worst, 'OK')

    out = dict(dir=root, prefix=prefix, window=[calib.get('t0'), calib.get('t1')],
               video=calib.get('video'), overall=overall, checks=checks,
               thresholds=th, series=dict(selected=n_series, near_miss=n_near),
               baseline=base.get('baseline', {}))
    with open(os.path.join(data, 'adequacy.json'), 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    with open(os.path.join(data, 'adequacy.md'), 'w') as f:
        f.write('| Проверка | Статус | Значение | Критерий |\n|---|---|---|---|\n')
        def _val(vv):
            if vv is None:
                return '—'
            if isinstance(vv, float) and not math.isfinite(vv):
                return '—'
            return vv
        for c in checks:
            v = c['value']
            if isinstance(v, dict):
                v = '; '.join(f'{k}={_val(vv)}' for k, vv in v.items() if vv is not None)
            else:
                v = _val(v)
            f.write(f"| {c['name']} | {c['status']} | {v} | {c['criterion']} |\n")
        f.write(f'\n**Итог: {overall}**\n')

    # ---------------------------------------------------------- график
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2))
    tf = np.array([num(x['t_video']) for x in frames])
    gap = np.array([num(x.get('gap_mm')) for x in frames])
    ax = axes[0][0]
    ax.plot(tf, gap, lw=0.8, color='#1f6fd1')
    for f_ in fits:
        ax.axvspan(f_['t0'], f_['t1'], color='#2ca02c', alpha=0.08)
    if len(t_imp):
        ax.scatter(t_imp, np.zeros(len(t_imp)), s=16, color='#d62728', zorder=4)
    ax.set_title('зазор и участки свободного полёта', fontsize=9)
    ax.set_xlabel('время видео, с')
    ax.set_ylabel('мм')
    ax.grid(True, alpha=0.3)

    ax = axes[0][1]
    if fits:
        accs = np.array([f_['acc'] for f_ in fits])
        ax.bar(np.arange(1, len(accs) + 1), accs, color='#1f6fd1', alpha=0.7)
        exp = -G / (k * k)
        ax.axhline(exp, color='#2ca02c', lw=1.2, ls='--', label=f'-g/k²={exp:.2f}')
        ax.axhline(exp * th.get('gravity_ratio_ok', [0.75, 1.3])[1], color='#2ca02c', lw=0.6, ls=':')
        ax.axhline(exp * th.get('gravity_ratio_ok', [0.75, 1.3])[0], color='#2ca02c', lw=0.6, ls=':')
        ax.legend(fontsize=7)
        ax.set_ylim(min(exp * 1.6, accs.min() * 1.1), 0)
    ax.set_title('ускорение свободного полёта, мм/с² видео', fontsize=9)
    ax.set_xlabel('участок')
    ax.grid(True, alpha=0.3)

    ax = axes[1][0]
    ids = np.array([num(x['id']) for x in impacts]) if impacts else np.array([])
    if len(ids):
        for iid, e_ in zip(ids, e):
            if np.isfinite(e_):
                ax.plot([iid, iid], [0, e_], color='#1f6fd1', lw=1.2)
        ax.plot(ids, e, 'o', color='#1f6fd1', ms=4)
        ax.axhline(1.0, color='#999', lw=0.6, ls='--')
    ax.set_title(f'e по ударам (медиана {e_med:.2f})' if np.isfinite(e_med) else 'e по ударам', fontsize=9)
    ax.set_xlabel('номер удара')
    ax.grid(True, alpha=0.3)

    ax = axes[1][1]
    if len(t_imp) > 1:
        per = float(series.get('table_period_video_s', calib.get('table_period_s', np.nan)))
        dt = np.diff(t_imp)
        if np.isfinite(per):
            ax.plot(np.arange(1, len(dt) + 1), dt / per, lw=1.0, color='#9467bd')
            ax.axhline(1.0, color='#333', lw=0.8)
            ax.axhline(1.0 + th.get('period_tol', 0.10), color='#d62728', lw=0.7, ls='--')
            ax.axhline(1.0 - th.get('period_tol', 0.10), color='#d62728', lw=0.7, ls='--')
    ax.set_title('dt ударов / период стола', fontsize=9)
    ax.set_xlabel('интервал')
    ax.grid(True, alpha=0.3)
    fig.suptitle(f"адекватность ({prefix or 'полное видео'}): {calib.get('video')} — {overall}",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(os.path.join(figdir, f'adequacy{sfx}.svg'))
    fig.savefig(os.path.join(picdir, f'adequacy{sfx}.png'), dpi=140)
    plt.close(fig)

    print(f'ИТОГ: {overall}')
    for c in checks:
        print(f"  [{c['status']}] {c['name']}: {c['value']}")
    print('записано', os.path.join(data, 'adequacy.json'))
    print('записано', os.path.join(figdir, f'adequacy{sfx}.svg'))


if __name__ == '__main__':
    main()
