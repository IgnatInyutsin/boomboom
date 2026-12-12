#!/usr/bin/env python3
"""Тепловые карты impact map по видео, отсортированные по средней частоте.

Каждая панель: x = phase_time_deg (0…360), y = v_before,
цвет = доля ударов в ячейке, %.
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
IN = CAD / "impact_map_v_before_phi.csv"
DPI = 200

X_MIN, X_MAX = 0.0, 360.0
X_BIN = 20.0
Y_MIN, Y_MAX = -2.6, 1.8
Y_BIN = 0.2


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


def main() -> None:
    rows = list(csv.DictReader(open(IN, encoding="utf-8")))
    by_video = defaultdict(list)
    for r in rows:
        x = num(r.get("phase_time_deg"))
        y = num(r.get("v_before_real_m_s"))
        if math.isfinite(x) and math.isfinite(y):
            by_video[r["video"]].append((x, y, num(r.get("f_real_hz")),
                                         int(num(r.get("used_main")) == 1)))
    freqs = {}
    for v, pts in by_video.items():
        vals = [p[2] for p in pts if p[3] and math.isfinite(p[2])]
        freqs[v] = float(np.mean(vals)) if vals else float("inf")
    videos = sorted(by_video, key=lambda v: (freqs[v], int(v[5:])))
    xe = np.arange(X_MIN, X_MAX + X_BIN * 0.5, X_BIN)
    ye = np.arange(Y_MIN, Y_MAX + Y_BIN * 0.5, Y_BIN)
    mats = {}
    vmax = 0.0
    for v in videos:
        pts = by_video[v]
        x = np.array([p[0] for p in pts], float)
        y = np.array([p[1] for p in pts], float)
        h, _, _ = np.histogram2d(x, y, bins=(xe, ye))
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
                       extent=[X_MIN, X_MAX, Y_MIN, Y_MAX], cmap=cmap,
                       vmin=0, vmax=vmax, interpolation="nearest", zorder=2)
        ax.axhline(0.0, color="#444444", linewidth=0.5, zorder=3)
        ax.axvline(0.0, color="#2166ac", linewidth=0.6,
                   linestyle=":", zorder=3)
        title = f"{v}, f_ср≈{freqs[v]:.2f} Гц, N={len(by_video[v])}"
        if v == "video6":
            title += " (диаг.)"
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlim(X_MIN, X_MAX)
        ax.set_ylim(Y_MIN, Y_MAX)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.tick_params(axis="both", labelsize=7)
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-4:]:
        ax.set_xlabel("φ, ° (0…360)", fontsize=9)
    for ax in axes[::4]:
        ax.set_ylabel("v_ball_pre, м/с", fontsize=9)
    fig.suptitle("Тепловые карты impact map по видео, отсортированы по средней f; "
                 "цвет — доля ударов в ячейке, %", fontsize=13.5, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    cb = fig.colorbar(im, ax=axes, orientation="vertical", fraction=0.02,
                      pad=0.01)
    cb.set_label("доля ударов в ячейке, %", fontsize=9)
    fig.savefig(FIG / "impact_map_heatmap_by_video_sorted.svg")
    fig.savefig(PIC / "impact_map_heatmap_by_video_sorted.png")
    plt.close(fig)

    # counts CSV
    with open(CAD / "impact_map_heatmap_by_video.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["video", "f_mean_hz", "x_bin", "phase_lo", "phase_hi",
                    "y_bin", "v_lo", "v_hi", "count", "percent"])
        for v in videos:
            pts = by_video[v]
            x = np.array([p[0] for p in pts], float)
            y = np.array([p[1] for p in pts], float)
            h, _, _ = np.histogram2d(x, y, bins=(xe, ye))
            for i in range(len(xe) - 1):
                for j in range(len(ye) - 1):
                    c = int(h[i, j])
                    w.writerow([v, f"{freqs[v]:.6f}", i + 1,
                                f"{xe[i]:.1f}", f"{xe[i+1]:.1f}",
                                j + 1, f"{ye[j]:.2f}", f"{ye[j+1]:.2f}",
                                c,
                                f"{(c / max(len(pts), 1) * 100.0):.6f}"])
    summary = {
        "source": "stages/movie06/cad/impact_map_v_before_phi.csv",
        "sort": "ascending mean f_real_hz (used_main=1)",
        "order": videos,
        "f_mean_hz": {v: freqs[v] for v in videos},
        "n_points": {v: len(by_video[v]) for v in videos},
        "x_bins": {"min": X_MIN, "max": X_MAX, "step": X_BIN,
                   "n": len(xe) - 1},
        "y_bins": {"min": Y_MIN, "max": Y_MAX, "step": Y_BIN,
                   "n": len(ye) - 1},
        "color": "percent of impacts per video",
        "checks": {
            "all_videos": len(videos) == 13,
            "sorted_ascending": all(freqs[videos[i]] <= freqs[videos[i + 1]]
                                    for i in range(len(videos) - 1)),
        },
    }
    (CAD / "impact_map_heatmap_by_video_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "impact_map_heatmap_by_video_sorted.svg",
              PIC / "impact_map_heatmap_by_video_sorted.png",
              CAD / "impact_map_heatmap_by_video.csv",
              CAD / "impact_map_heatmap_by_video_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("order:", videos)
    print("f_mean:", {v: round(freqs[v], 3) for v in videos})


if __name__ == "__main__":
    main()
