#!/usr/bin/env python3
"""Тепловая карта режимов только для видео со стабильной частотой.

Критерий: CV(f) = std(f)/mean(f) <= 7.5 % по used_main=1.
Каждая панель нормирована на N этого видео; цвет — % ударов в ячейке.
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
LO, HI = -2.5, 3.5
STEP = 0.25
TICKS = [0.25, 0.5, 1.0, 2.0, 4.0]
CV_MAX = 0.075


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


def freq_stats() -> dict[str, dict]:
    vals = defaultdict(list)
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8")):
        if r.get("source") != "movie04" or r.get("used_main") != "1":
            continue
        f = num(r.get("f_real_hz"))
        if math.isfinite(f) and f > 0:
            vals[r["video"]].append(f)
    out = {}
    for v, a in vals.items():
        x = np.array(a, float)
        mean = float(np.mean(x))
        std = float(np.std(x, ddof=1)) if len(x) > 1 else 0.0
        out[v] = {"n": len(x), "mean": mean, "std": std,
                  "cv": std / mean if mean > 0 else float("inf")}
    return out


def main() -> None:
    stats = freq_stats()
    by_video = defaultdict(list)
    for r in csv.DictReader(open(IMPACTS, encoding="utf-8")):
        a, b = num(r.get("r_left")), num(r.get("r_right"))
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            by_video[r["video"]].append((math.log2(a), math.log2(b)))
    videos = sorted(
        [v for v in by_video if stats.get(v, {}).get("cv", 1e9) <= CV_MAX],
        key=lambda v: (stats[v]["mean"], int(v[5:])),
    )
    excluded = sorted(
        [v for v in by_video if v not in videos],
        key=lambda v: (stats.get(v, {}).get("cv", 1e9), int(v[5:])),
    )
    xe = np.arange(LO, HI + STEP * 0.5, STEP)
    mats = {}
    vmax = 0.0
    outside = {}
    for v in videos:
        pts = by_video[v]
        x = np.array([p[0] for p in pts], float)
        y = np.array([p[1] for p in pts], float)
        m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
        outside[v] = int(np.sum(~m))
        h, _, _ = np.histogram2d(x[m], y[m], bins=(xe, xe))
        pct = h / max(len(pts), 1) * 100.0
        mats[v] = pct
        vmax = max(vmax, float(pct.max()))
    vmax = max(vmax, 1.0)

    ncol = 3
    nrow = int(math.ceil(len(videos) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(15.0, 4.8 * nrow), dpi=DPI,
                             sharex=True, sharey=True)
    axes = np.atleast_1d(axes).ravel()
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
        st = stats[v]
        ax.set_title(f"{v}, f_ср≈{st['mean']:.2f} Гц, "
                     f"CV={st['cv'] * 100:.1f}%, N={len(by_video[v])}",
                     fontsize=9, loc="left")
        ax.tick_params(axis="both", labelsize=7)
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-ncol:]:
        ax.set_xlabel("r_left = Δt/T до удара", fontsize=9)
    for ax in axes[::ncol]:
        ax.set_ylabel("r_right = Δt/T после удара", fontsize=9)
    fig.subplots_adjust(left=0.06, right=0.90, top=0.92, bottom=0.06,
                        wspace=0.18, hspace=0.22)
    cax = fig.add_axes([0.92, 0.15, 0.015, 0.70])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("доля ударов в ячейке, % (внутри видео)", fontsize=9)
    fig.suptitle(f"Тепловая карта режимов: только видео с CV(f) ≤ {CV_MAX:.1%}; "
                 "каждая панель нормирована на своё N; сортировка по средней f",
                 fontsize=13.0, y=0.99)
    fig.savefig(FIG / "mode_map_stable_freq_heatmap.svg")
    fig.savefig(PIC / "mode_map_stable_freq_heatmap.png")
    plt.close(fig)

    # CSV count/percent
    with open(CAD / "mode_map_stable_freq_heatmap.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["video", "f_mean_hz", "cv", "x_bin", "log2_r_left_lo",
                    "log2_r_left_hi", "y_bin", "log2_r_right_lo",
                    "log2_r_right_hi", "count", "percent"])
        for v in videos:
            pts = by_video[v]
            x = np.array([p[0] for p in pts], float)
            y = np.array([p[1] for p in pts], float)
            m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
            h, _, _ = np.histogram2d(x[m], y[m], bins=(xe, xe))
            for i in range(len(xe) - 1):
                for j in range(len(xe) - 1):
                    c = int(h[i, j])
                    w.writerow([v, f"{stats[v]['mean']:.6f}",
                                f"{stats[v]['cv']:.6f}", i + 1,
                                f"{xe[i]:.3f}", f"{xe[i+1]:.3f}",
                                j + 1, f"{xe[j]:.3f}", f"{xe[j+1]:.3f}",
                                c, f"{c / max(len(pts), 1) * 100.0:.6f}"])
    summary = {
        "source": "stages/movie06/cad/mode_map_impacts.csv",
        "criterion": f"CV(f)=std/mean <= {CV_MAX:.3f}",
        "kept": videos,
        "excluded": excluded,
        "stats": {v: stats[v] for v in sorted(stats, key=lambda z: int(z[5:]))},
        "n_points": {v: len(by_video[v]) for v in videos},
        "n_outside_log_range": outside,
        "color": "percent of impacts per video",
        "checks": {
            "kept_sorted_by_mean_f": all(
                stats[videos[i]]["mean"] <= stats[videos[i + 1]]["mean"]
                for i in range(len(videos) - 1)),
            "kept_cv_le_threshold": all(stats[v]["cv"] <= CV_MAX for v in videos),
        },
    }
    (CAD / "mode_map_stable_freq_heatmap_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "mode_map_stable_freq_heatmap.svg",
              PIC / "mode_map_stable_freq_heatmap.png",
              CAD / "mode_map_stable_freq_heatmap.csv",
              CAD / "mode_map_stable_freq_heatmap_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("kept:", videos)
    print("excluded:", excluded)


if __name__ == "__main__":
    main()
