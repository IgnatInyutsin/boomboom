#!/usr/bin/env python3
"""Карта режимов только точками: r_left от r_right, без плотности/heatmap.

Вход: cad/mode_map_impacts.csv.
Выход: fig/mode_map_points.svg, pic/mode_map_points.png.
Точки не соединяются; диагональ — только опорная линия.
"""
from __future__ import annotations

import csv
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
IN = CAD / "mode_map_impacts.csv"
DPI = 220
LO, HI = -2.5, 3.5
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


def main() -> None:
    rows = list(csv.DictReader(open(IN, encoding="utf-8")))
    xs, ys = [], []
    for r in rows:
        a = num(r.get("r_left"))
        b = num(r.get("r_right"))
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            xs.append(a)
            ys.append(b)
    xr = np.array(xs, float)
    yr = np.array(ys, float)
    x = np.log2(xr)
    y = np.log2(yr)
    m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
    out = int(np.sum(~m))
    x = x[m]
    y = y[m]

    fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=DPI)
    ax.scatter(x, y, s=20, color="#1f4e79", alpha=0.55,
               edgecolor="none", zorder=3)
    ax.plot([LO, HI], [LO, HI], color="#222222", linewidth=1.1,
            linestyle="--", zorder=2,
            label="r_left = r_right (устойчивый режим)")
    for q in TICKS:
        t = np.log2(q)
        ax.axvline(t, color="#9ecae1", linewidth=0.7,
                   linestyle=":", zorder=1)
        ax.axhline(t, color="#9ecae1", linewidth=0.7,
                   linestyle=":", zorder=1)
    ax.set_xlim(LO, HI)
    ax.set_ylim(LO, HI)
    ax.set_xticks([np.log2(q) for q in TICKS],
                  labels=[f"{q:g}" for q in TICKS])
    ax.set_yticks([np.log2(q) for q in TICKS],
                  labels=[f"{q:g}" for q in TICKS])
    ax.set_xlabel("r_left = Δt_left / T_left (периодов стола)")
    ax.set_ylabel("r_right = Δt_right / T_right (периодов стола)")
    ax.set_title("Карта режимов: точки r_left от r_right; точки не соединены",
                 loc="left", fontsize=11.5)
    ax.set_aspect("equal")
    ax.grid(False)
    ax.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.92)
    annot = {
        (1, 1): ("1T–1T", 12, 8),
        (2, 2): ("2T–2T", 10, 8),
        (4, 4): ("4T–4T", 0, -16),
        (1, 2): ("1T→2T", 10, 6),
        (2, 1): ("2T→1T", 10, -14),
        (1, 4): ("1T→4T", 12, 6),
        (4, 1): ("4T→1T", 12, -14),
    }
    for (qx, qy), (text, dx, dy) in annot.items():
        ax.annotate(text, xy=(np.log2(qx), np.log2(qy)),
                    xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color="#111111",
                    bbox=dict(boxstyle="round,pad=0.18", facecolor="white",
                              edgecolor="#cccccc", alpha=0.85),
                    arrowprops=dict(arrowstyle="-", color="#777777",
                                    linewidth=0.6), zorder=6)
    if out:
        ax.text(0.99, 0.02, f"вне диапазона 0.18…11: {out}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#fff3cd",
                          edgecolor="#e0b000", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_points.svg")
    fig.savefig(PIC / "mode_map_points.png")
    plt.close(fig)

    # Линейный масштаб 0…5 — отдельный файл.
    lo, hi = 0.0, 5.0
    ml = (xr >= lo) & (xr <= hi) & (yr >= lo) & (yr <= hi)
    outl = int(np.sum(~ml))
    fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=DPI)
    ax.scatter(xr[ml], yr[ml], s=20, color="#1f4e79", alpha=0.55,
               edgecolor="none", zorder=3)
    ax.plot([lo, hi], [lo, hi], color="#222222", linewidth=1.1,
            linestyle="--", zorder=2,
            label="r_left = r_right (устойчивый режим)")
    for q in TICKS:
        ax.axvline(q, color="#9ecae1", linewidth=0.7,
                   linestyle=":", zorder=1)
        ax.axhline(q, color="#9ecae1", linewidth=0.7,
                   linestyle=":", zorder=1)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ticks_l = [0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
    ax.set_xticks(ticks_l, labels=[f"{t:g}" for t in ticks_l])
    ax.set_yticks(ticks_l, labels=[f"{t:g}" for t in ticks_l])
    ax.set_xlabel("r_left = Δt_left / T_left (периодов стола)")
    ax.set_ylabel("r_right = Δt_right / T_right (периодов стола)")
    ax.set_title("Карта режимов: точки r_left от r_right, линейный масштаб; точки не соединены",
                 loc="left", fontsize=11.5)
    ax.set_aspect("equal")
    ax.grid(False)
    ax.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.92)
    for (qx, qy), (text, dx, dy) in annot.items():
        ax.annotate(text, xy=(qx, qy),
                    xytext=(dx, dy), textcoords="offset points",
                    fontsize=8.5, color="#111111",
                    bbox=dict(boxstyle="round,pad=0.18", facecolor="white",
                              edgecolor="#cccccc", alpha=0.85),
                    arrowprops=dict(arrowstyle="-", color="#777777",
                                    linewidth=0.6), zorder=6)
    if outl:
        ax.text(0.99, 0.02, f"вне диапазона 0…5: {outl}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#fff3cd",
                          edgecolor="#e0b000", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_points_linear.svg")
    fig.savefig(PIC / "mode_map_points_linear.png")
    plt.close(fig)
    for p in [FIG / "mode_map_points.svg", PIC / "mode_map_points.png",
              FIG / "mode_map_points_linear.svg", PIC / "mode_map_points_linear.png"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(f"точек в диапазоне: {len(x)}; вне диапазона: {out}")


if __name__ == "__main__":
    main()
