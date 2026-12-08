#!/usr/bin/env python3
"""Дополнительные графики набора movie02: скорости, ускорения, фаза, e.

Вход: calib.json, measurements.csv, impacts.csv; выход — fig/*.svg и
pic/*.png внутри папки видео (как figures.py).
"""
import argparse
import csv
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def num(s):
    try:
        return float(s) if s not in ('', None) else np.nan
    except (TypeError, ValueError):
        return np.nan


def real_axis(ax, k):
    sec = ax.secondary_xaxis('top', functions=(lambda t: t / k, lambda tr: tr * k))
    sec.set_xlabel(f'реальное время, с (k={k:.0f})', fontsize=8)
    sec.tick_params(labelsize=7)


def impact_marks(ax, impacts):
    for im in impacts:
        ax.axvline(num(im['t_video']), color='#d62728', lw=0.5, alpha=0.3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('calib')
    ap.add_argument('--measurements', required=True)
    ap.add_argument('--impacts', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--tag', default='')
    ap.add_argument('--k', type=float, default=16.0)
    args = ap.parse_args()

    sfx = f'_{args.tag}' if args.tag else ''
    figdir = os.path.join(os.path.abspath(args.outdir), 'fig')
    picdir = os.path.join(os.path.abspath(args.outdir), 'pic')
    os.makedirs(figdir, exist_ok=True)
    os.makedirs(picdir, exist_ok=True)

    rows = load(args.measurements)
    frames = [r for r in rows if r.get('row_type') == 'frame']
    impacts = load(args.impacts)
    impacts_ph = [r for r in rows if r.get('row_type') == 'impact']

    def col(name):
        return np.array([num(r.get(name)) for r in frames])

    t = col('t_video')
    k = float(args.k)
    title = json.load(open(args.calib))['video']

    # ---------------------------------------------------------- скорости
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True)
    ax = axes[0]
    ax.plot(t, col('v_table_mm_s'), lw=0.9, color='#1f6fd1', label='стол')
    ax.plot(t, col('v_ball_mm_s'), lw=0.8, color='#d62728', label='шарик')
    impact_marks(ax, impacts)
    ax.axhline(0, color='#999', lw=0.6)
    ax.set_ylabel('скорость, мм/с видео')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    ax.set_title(f'{title}: скорости (единицы видео)', fontsize=10)
    real_axis(ax, k)

    ax = axes[1]
    ax.plot(t, col('v_ball_real_mm_s') / 1000.0, lw=0.8,
            color='#d62728', label='шарик')
    impact_marks(ax, impacts)
    ax.axhline(0, color='#999', lw=0.6)
    ax.set_ylabel('скорость шарика, м/с реально')
    ax.set_xlabel('время видео, с')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    real_axis(ax, k)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, f'velocity{sfx}.svg'))
    fig.savefig(os.path.join(picdir, f'velocity{sfx}.png'), dpi=140)
    plt.close(fig)

    # -------------------------------------------------------- ускорения
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True)
    ax = axes[0]
    ax.plot(t, col('a_table_mm_s2'), lw=0.9, color='#1f6fd1', label='стол')
    ax.plot(t, col('a_ball_mm_s2'), lw=0.8, color='#d62728', label='шарик')
    impact_marks(ax, impacts)
    ax.axhline(0, color='#999', lw=0.6)
    ax.set_ylabel('ускорение, мм/с² видео')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    ax.set_title(f'{title}: ускорения (единицы видео)', fontsize=10)
    real_axis(ax, k)

    ax = axes[1]
    ax.plot(t, col('a_ball_real_mm_s2') / 1000.0, lw=0.8,
            color='#d62728', label='шарик')
    ax.axhline(-9.81, color='#2ca02c', lw=0.9, ls='--', label='−g')
    impact_marks(ax, impacts)
    ax.axhline(0, color='#999', lw=0.6)
    ax.set_ylabel('ускорение шарика, м/с² реально')
    ax.set_xlabel('время видео, с')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right', fontsize=8)
    real_axis(ax, k)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, f'acceleration{sfx}.svg'))
    fig.savefig(os.path.join(picdir, f'acceleration{sfx}.png'), dpi=140)
    plt.close(fig)

    # -------------------------------------------------------------- фаза
    ph = col('phase_deg')
    fig, axes = plt.subplots(2, 1, figsize=(11, 6.0), sharex=True)
    ax = axes[0]
    ax.plot(t, ph, lw=1.0, color='#1f6fd1', label='фаза стола')
    if impacts_ph:
        ti = np.array([num(x['t_video']) for x in impacts_ph])
        pi = np.array([num(x['phase_deg']) for x in impacts_ph])
        ax.scatter(ti, pi, s=22, color='#d62728', zorder=5, label='удары')
    ax.set_ylabel('фаза, °')
    ax.set_ylim(-5, 365)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    ax.set_title(f'{title}: фаза стола и ударов', fontsize=10)
    real_axis(ax, k)

    ax = axes[1]
    if len(t) > 3:
        dph = np.diff(ph)
        dph = np.where(dph < -180, dph + 360, np.where(dph > 180, dph - 360, dph))
        dt = np.diff(t)
        with np.errstate(divide='ignore', invalid='ignore'):
            per = np.where(dph > 0, 360.0 * dt / dph, np.nan)
        ax.plot(t[1:], per, lw=0.8, color='#9467bd', label='локальный период')
        ax.axhline(np.nanmedian(per), color='#333', lw=0.8, ls='--',
                   label=f'медиана {np.nanmedian(per):.2f} с')
    ax.set_ylabel('период стола, с')
    ax.set_xlabel('время видео, с')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    real_axis(ax, k)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, f'phase{sfx}.svg'))
    fig.savefig(os.path.join(picdir, f'phase{sfx}.png'), dpi=140)
    plt.close(fig)

    # ------------------------------------------------ e от номера удара
    ids = np.array([num(x['id']) for x in impacts])
    ee = np.array([num(x['e']) for x in impacts])
    fig, ax = plt.subplots(figsize=(10, 4.2))
    if len(ids):
        for iid, e in zip(ids, ee):
            if np.isfinite(e):
                ax.plot([iid, iid], [0, e], color='#1f6fd1', lw=1.5)
                ax.plot(iid, e, 'o', color='#1f6fd1', ms=5)
                ax.annotate(f'{e:.2f}', (iid, e), textcoords='offset points',
                            xytext=(4, 4), fontsize=7)
            else:
                ax.plot(iid, 0, 'x', color='#999', ms=5)
        med = np.nanmedian(ee)
        if np.isfinite(med):
            ax.axhline(med, color='#2ca02c', lw=1.0, ls='--', label=f'медиана {med:.2f}')
    ax.axhline(0, color='#333', lw=0.8)
    ax.set_xlabel('номер удара')
    ax.set_ylabel('e')
    ax.set_title(f'{title}: коэффициент восстановления по ударам', fontsize=10)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right', fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(figdir, f'e_vs_impact{sfx}.svg'))
    fig.savefig(os.path.join(picdir, f'e_vs_impact{sfx}.png'), dpi=140)
    plt.close(fig)

    print('дополнительные графики записаны в', figdir, 'и', picdir)


if __name__ == '__main__':
    main()
