#!/usr/bin/env python3
"""Карта режимов для всех видео: r_left × r_right с подкраской по плотности.

r_left  = dt/T до удара
r_right = dt/T после удара
Точки — удары; цвет — локальная плотность (KDE, нормировка внутри видео).
Панели отсортированы по средней реальной частоте f=16/T.
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from scipy.stats import gaussian_kde

from mode_map_gamma import video_gamma

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
IMPACTS = CAD / "mode_map_impacts.csv"
ALL_POINTS = CAD / "all_points.csv"
DPI = 200
LO, HI = -2.5, 3.5  # log2: 0.177 .. 11.3
TICKS = [0.25, 0.5, 1.0, 2.0, 4.0]


def num(value) -> float:
    if value is None:
        return float("nan")
    text = str(value).strip()
    if text in ("", "nan", "NaN", "None"):
        return float("nan")
    try:
        return float(text)
    except ValueError:
        return float("nan")


def frequencies() -> dict[str, dict]:
    rows = list(csv.DictReader(open(ALL_POINTS, encoding="utf-8")))
    vals = defaultdict(list)
    for r in rows:
        if r.get("source") != "movie04" or r.get("used_main") != "1":
            continue
        f = num(r.get("f_real_hz"))
        if math.isfinite(f) and f > 0:
            vals[r["video"]].append(f)
    return {v: {"mean": float(np.mean(x)), "median": float(np.median(x)),
                "n": len(x)} for v, x in vals.items()}


def main() -> None:
    freqs = frequencies()
    gamma_v = video_gamma()
    by_video = defaultdict(list)
    for r in csv.DictReader(open(IMPACTS, encoding="utf-8")):
        a = num(r.get("r_left"))
        b = num(r.get("r_right"))
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            by_video[r["video"]].append((a, b))
    videos = sorted(by_video, key=lambda v: (freqs.get(v, {}).get("mean", 1e9),
                                             int(v[5:])))
    fig, axes = plt.subplots(4, 4, figsize=(22.0, 18.0), dpi=DPI,
                             sharex=True, sharey=True)
    axes = axes.ravel()
    cmap = plt.cm.viridis
    norm = Normalize(vmin=0.0, vmax=1.0)
    outside = {}
    for ax, v in zip(axes, videos):
        pts = by_video[v]
        a = np.array([p[0] for p in pts], float)
        b = np.array([p[1] for p in pts], float)
        lx, ly = np.log2(a), np.log2(b)
        m = (lx >= LO) & (lx <= HI) & (ly >= LO) & (ly <= HI)
        outside[v] = int(np.sum(~m))
        x, y = lx[m], ly[m]
        dens = np.zeros(len(x), float)
        if len(x) >= 10:
            try:
                kde = gaussian_kde(np.vstack([x, y]), bw_method=0.22)
                dens = kde(np.vstack([x, y]))
                if dens.max() > 0:
                    dens = dens / dens.max()
            except Exception:
                dens = np.zeros(len(x), float)
        ax.scatter(x, y, c=dens, cmap=cmap, norm=norm, s=18,
                   alpha=0.82, edgecolor="none", zorder=3)
        ax.plot([LO, HI], [LO, HI], color="#222222", linewidth=0.9,
                linestyle="--", zorder=2)
        for q in TICKS:
            t = np.log2(q)
            ax.axvline(t, color="#9ecae1", linewidth=0.6,
                       linestyle=":", zorder=1)
            ax.axhline(t, color="#9ecae1", linewidth=0.6,
                       linestyle=":", zorder=1)
        ax.set_xlim(LO, HI)
        ax.set_ylim(LO, HI)
        ax.set_xticks([np.log2(q) for q in TICKS],
                      labels=[f"{q:g}" for q in TICKS])
        ax.set_yticks([np.log2(q) for q in TICKS],
                      labels=[f"{q:g}" for q in TICKS])
        fmean = freqs.get(v, {}).get("mean")
        title = (f"{v}, f_ср≈{fmean:.2f} Гц, "
                 f"Γ_med≈{gamma_v.get(v, float('nan')):.2f}, N={len(pts)}"
                 if fmean is not None else f"{v}, N={len(pts)}")
        if v == "video6":
            title += " (диаг.)"
        ax.set_title(title, fontsize=9, loc="left")
        ax.tick_params(axis="both", labelsize=7)
        ax.set_aspect("equal")
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-4:]:
        ax.set_xlabel("r_left = Δt/T до удара", fontsize=9)
    for ax in axes[::4]:
        ax.set_ylabel("r_right = Δt/T после удара", fontsize=9)
    sm = ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    fig.subplots_adjust(left=0.05, right=0.90, top=0.94, bottom=0.05,
                        wspace=0.18, hspace=0.18)
    cax = fig.add_axes([0.92, 0.15, 0.015, 0.70])
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("локальная плотность (норм. внутри видео)", fontsize=9)
    fig.suptitle("Карта режимов для всех видео: r_left × r_right, "
                 "цвет — плотность; панели отсортированы по средней f",
                 fontsize=13.5, y=0.995)
    fig.savefig(FIG / "mode_map_all_videos_density.svg")
    fig.savefig(PIC / "mode_map_all_videos_density.png")
    plt.close(fig)

    summary = {
        "source": "stages/movie06/cad/mode_map_impacts.csv",
        "x": "r_left = dt/T before impact",
        "y": "r_right = dt/T after impact",
        "color": "local Gaussian KDE density, normalized per video",
        "sort": "ascending mean f_real_hz",
        "order": videos,
        "f_mean_hz": {v: freqs.get(v, {}).get("mean") for v in videos},
        "n_points": {v: len(by_video[v]) for v in videos},
        "n_outside": outside,
        "log2_range": [LO, HI],
        "checks": {
            "all_videos": len(videos) == 13,
            "sorted_ascending": all(
                (freqs.get(videos[i], {}).get("mean", 1e9)
                 <= freqs.get(videos[i + 1], {}).get("mean", 1e9))
                for i in range(len(videos) - 1)),
        },
    }
    (CAD / "mode_map_all_videos_density_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "mode_map_all_videos_density.svg",
              PIC / "mode_map_all_videos_density.png",
              CAD / "mode_map_all_videos_density_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("order:", videos)
    print("outside:", outside)


if __name__ == "__main__":
    main()
