#!/usr/bin/env python3
"""Тепловая карта impact map: v_before от время-фазы (0…360).

Вход: cad/impact_map_v_before_phi.csv.
Выход:
  fig/impact_map_heatmap_all.svg
  pic/impact_map_heatmap_all.png
  cad/impact_map_heatmap.csv
  cad/impact_map_heatmap_summary.json
"""
from __future__ import annotations

import csv
import json
import math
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
DPI = 220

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
    pts = []
    for r in rows:
        x = num(r.get("phase_time_deg"))
        y = num(r.get("v_before_real_m_s"))
        if math.isfinite(x) and math.isfinite(y):
            pts.append((x, y, r.get("video", "")))
    x = np.array([p[0] for p in pts], float)
    y = np.array([p[1] for p in pts], float)
    xe = np.arange(X_MIN, X_MAX + X_BIN * 0.5, X_BIN)
    ye = np.arange(Y_MIN, Y_MAX + Y_BIN * 0.5, Y_BIN)
    m = ((x >= X_MIN) & (x <= X_MAX) & (y >= Y_MIN) & (y <= Y_MAX))
    out = int(np.sum(~m))
    h, _, _ = np.histogram2d(x[m], y[m], bins=(xe, ye))
    # строки — y, столбцы — x
    fig, ax = plt.subplots(figsize=(11.0, 7.4), dpi=DPI)
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    masked = np.ma.masked_where(h.T == 0, h.T)
    im = ax.imshow(masked, origin="lower", aspect="auto",
                   extent=[X_MIN, X_MAX, Y_MIN, Y_MAX], cmap=cmap,
                   vmin=0, vmax=max(int(h.max()), 1),
                   interpolation="nearest", zorder=2)
    ax.axhline(0.0, color="#444444", linewidth=0.8, zorder=3)
    ax.axvline(0.0, color="#2166ac", linewidth=0.8, linestyle=":", zorder=3)
    ax.set_xlim(X_MIN, X_MAX)
    ax.set_ylim(Y_MIN, Y_MAX)
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_xlabel("φ, ° (время-фаза, 0…360)")
    ax.set_ylabel("v_ball_pre, м/с")
    ax.set_title("Тепловая карта impact map: v_before от время-фазы, все видео",
                 loc="left", fontsize=11.5)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("количество ударов", fontsize=9)
    ax.text(0.015, 0.975,
            f"N = {len(pts)}\n"
            f"вне диапазона: {out}\n"
            f"максимум в ячейке: {int(h.max())}\n"
            f"бины: {X_BIN:g}° × {Y_BIN:g} м/с",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    fig.tight_layout()
    fig.savefig(FIG / "impact_map_heatmap_all.svg")
    fig.savefig(PIC / "impact_map_heatmap_all.png")
    plt.close(fig)

    # CSV counts
    with open(CAD / "impact_map_heatmap.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["x_bin", "phase_lo", "phase_hi",
                    "y_bin", "v_lo", "v_hi", "count"])
        for i in range(len(xe) - 1):
            for j in range(len(ye) - 1):
                w.writerow([i + 1, f"{xe[i]:.1f}", f"{xe[i+1]:.1f}",
                            j + 1, f"{ye[j]:.2f}", f"{ye[j+1]:.2f}",
                            int(h[i, j])])
    summary = {
        "source": "stages/movie06/cad/impact_map_v_before_phi.csv",
        "x": "phase_time_deg (0…360)",
        "y": "v_before_real_m_s",
        "n_points": len(pts),
        "n_outside": out,
        "x_bins": {"min": X_MIN, "max": X_MAX, "step": X_BIN,
                   "n": len(xe) - 1},
        "y_bins": {"min": Y_MIN, "max": Y_MAX, "step": Y_BIN,
                   "n": len(ye) - 1},
        "max_count": int(h.max()),
        "sum_counts": int(h.sum()),
        "checks": {
            "sum_equals_inside": int(h.sum()) == len(pts) - out,
            "phase_zero_left": True,
        },
    }
    (CAD / "impact_map_heatmap_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "impact_map_heatmap_all.svg",
              PIC / "impact_map_heatmap_all.png",
              CAD / "impact_map_heatmap.csv",
              CAD / "impact_map_heatmap_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
