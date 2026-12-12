#!/usr/bin/env python3
"""Тепловая карта режимов r_left × r_right для всех видео.

Каждая панель нормирована на число точек в своей выборке:
цвет = доля ударов в ячейке, %.
Панели отсортированы по средней реальной частоте.
Оси логарифмические (log2), как в карте режимов.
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

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
IMPACTS = CAD / "mode_map_impacts.csv"
ALL_POINTS = CAD / "all_points.csv"
DPI = 200
LO, HI = -2.5, 3.5  # log2: 0.177 .. 11.3
STEP = 0.25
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


def frequencies() -> dict[str, float]:
    vals = defaultdict(list)
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8")):
        if r.get("source") != "movie04" or r.get("used_main") != "1":
            continue
        f = num(r.get("f_real_hz"))
        if math.isfinite(f) and f > 0:
            vals[r["video"]].append(f)
    return {v: float(np.mean(x)) for v, x in vals.items() if x}


def main() -> None:
    freqs = frequencies()
    by_video = defaultdict(list)
    for r in csv.DictReader(open(IMPACTS, encoding="utf-8")):
        a, b = num(r.get("r_left")), num(r.get("r_right"))
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            by_video[r["video"]].append((math.log2(a), math.log2(b)))
    videos = sorted(by_video, key=lambda v: (freqs.get(v, 1e9), int(v[5:])))
    edges = np.arange(LO, HI + STEP * 0.5, STEP)
    mats = {}
    outside = {}
    vmax = 0.0
    for v in videos:
        pts = by_video[v]
        x = np.array([p[0] for p in pts], float)
        y = np.array([p[1] for p in pts], float)
        m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
        outside[v] = int(np.sum(~m))
        h, _, _ = np.histogram2d(x[m], y[m], bins=(edges, edges))
        pct = h / max(len(pts), 1) * 100.0
        mats[v] = pct
        vmax = max(vmax, float(pct.max()))
    vmax = max(vmax, 1.0)

    fig, axes = plt.subplots(4, 4, figsize=(22.0, 18.0), dpi=DPI,
                             sharex=True, sharey=True)
    axes = axes.ravel()
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    im = None
    for ax, v in zip(axes, videos):
        masked = np.ma.masked_where(mats[v].T == 0, mats[v].T)
        im = ax.imshow(masked, origin="lower", aspect="auto",
                       extent=[LO, HI, LO, HI], cmap=cmap,
                       vmin=0, vmax=vmax, interpolation="nearest", zorder=2)
        ax.plot([LO, HI], [LO, HI], color="#222222", linewidth=0.9,
                linestyle="--", zorder=3)
        for q in TICKS:
            t = np.log2(q)
            ax.axvline(t, color="#2166ac", linewidth=0.6,
                       linestyle=":", zorder=3)
            ax.axhline(t, color="#2166ac", linewidth=0.6,
                       linestyle=":", zorder=3)
        ax.set_xlim(LO, HI)
        ax.set_ylim(LO, HI)
        ax.set_xticks([np.log2(q) for q in TICKS],
                      labels=[f"{q:g}" for q in TICKS])
        ax.set_yticks([np.log2(q) for q in TICKS],
                      labels=[f"{q:g}" for q in TICKS])
        title = (f"{v}, f_ср≈{freqs.get(v, float('nan')):.2f} Гц, "
                 f"N={len(by_video[v])}")
        if v == "video6":
            title += " (диаг.)"
        ax.set_title(title, fontsize=9, loc="left")
        ax.tick_params(axis="both", labelsize=7)
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-4:]:
        ax.set_xlabel("r_left = Δt/T до удара", fontsize=9)
    for ax in axes[::4]:
        ax.set_ylabel("r_right = Δt/T после удара", fontsize=9)
    fig.subplots_adjust(left=0.05, right=0.90, top=0.94, bottom=0.05,
                        wspace=0.18, hspace=0.18)
    cax = fig.add_axes([0.92, 0.15, 0.015, 0.70])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("доля ударов в ячейке, % (нормировка внутри видео)",
                 fontsize=9)
    fig.suptitle("Тепловая карта режимов r_left × r_right для всех видео; "
                 "каждая панель нормирована на свою выборку; "
                 "сортировка по средней f", fontsize=13.5, y=0.995)
    fig.savefig(FIG / "mode_map_all_videos_heatmap.svg")
    fig.savefig(PIC / "mode_map_all_videos_heatmap.png")
    plt.close(fig)

    # CSV counts/percent
    with open(CAD / "mode_map_all_videos_heatmap.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["video", "f_mean_hz", "x_bin", "log2_r_left_lo",
                    "log2_r_left_hi", "y_bin", "log2_r_right_lo",
                    "log2_r_right_hi", "count", "percent"])
        for v in videos:
            pts = by_video[v]
            x = np.array([p[0] for p in pts], float)
            y = np.array([p[1] for p in pts], float)
            m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
            h, _, _ = np.histogram2d(x[m], y[m], bins=(edges, edges))
            for i in range(len(edges) - 1):
                for j in range(len(edges) - 1):
                    c = int(h[i, j])
                    w.writerow([v, f"{freqs.get(v, float('nan')):.6f}",
                                i + 1, f"{edges[i]:.3f}", f"{edges[i+1]:.3f}",
                                j + 1, f"{edges[j]:.3f}", f"{edges[j+1]:.3f}",
                                c, f"{c / max(len(pts), 1) * 100.0:.6f}"])
    summary = {
        "source": "stages/movie06/cad/mode_map_impacts.csv",
        "x": "log2(r_left), r_left = dt/T before impact",
        "y": "log2(r_right), r_right = dt/T after impact",
        "color": "percent of impacts in bin per video (normalized by own N)",
        "sort": "ascending mean f_real_hz",
        "order": videos,
        "f_mean_hz": {v: freqs.get(v) for v in videos},
        "n_points": {v: len(by_video[v]) for v in videos},
        "n_outside": outside,
        "log2_range": [LO, HI],
        "log2_bin": STEP,
        "max_percent": vmax,
        "checks": {
            "all_videos": len(videos) == 13,
            "sorted_ascending": all(
                freqs.get(videos[i], 1e9) <= freqs.get(videos[i + 1], 1e9)
                for i in range(len(videos) - 1)),
        },
    }
    (CAD / "mode_map_all_videos_heatmap_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "mode_map_all_videos_heatmap.svg",
              PIC / "mode_map_all_videos_heatmap.png",
              CAD / "mode_map_all_videos_heatmap.csv",
              CAD / "mode_map_all_videos_heatmap_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("order:", videos)


if __name__ == "__main__":
    main()
