#!/usr/bin/env python3
"""Непрерывная карта режимов: r_left от r_right, точки без соединения.

Вход: cad/mode_map_impacts.csv (r_left, r_right).
Выход: fig/mode_map_continuous.svg, pic/mode_map_continuous.png.
Оси логарифмические, точки окрашены локальной плотностью.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import gaussian_kde

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
IN = CAD / "mode_map_impacts.csv"
DPI = 220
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


def main() -> None:
    rows = list(csv.DictReader(open(IN, encoding="utf-8")))
    xs, ys = [], []
    for r in rows:
        a = num(r.get("r_left"))
        b = num(r.get("r_right"))
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            xs.append(a)
            ys.append(b)
    x = np.array(xs, float)
    y = np.array(ys, float)
    xr, yr = x.copy(), y.copy()
    lx = np.log2(x)
    ly = np.log2(y)
    m = (lx >= LO) & (lx <= HI) & (ly >= LO) & (ly <= HI)
    out = int(np.sum(~m))
    lx = lx[m]
    ly = ly[m]

    # локальная плотность в лог-координатах
    dens = np.zeros(len(lx), float)
    if len(lx) >= 10:
        kde = gaussian_kde(np.vstack([lx, ly]), bw_method=0.18)
        dens = kde(np.vstack([lx, ly]))

    fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=DPI)
    sc = ax.scatter(lx, ly, c=dens, s=22, cmap="magma",
                    edgecolor="none", alpha=0.78, zorder=3)
    ax.plot([LO, HI], [LO, HI], color="#222222", linewidth=1.1,
            linestyle="--", zorder=2, label="r_left = r_right (устойчивый режим)")
    for q in TICKS:
        t = np.log2(q)
        ax.axvline(t, color="#6baed6", linewidth=0.7, linestyle=":", zorder=1)
        ax.axhline(t, color="#6baed6", linewidth=0.7, linestyle=":", zorder=1)
    ax.set_xlim(LO, HI)
    ax.set_ylim(LO, HI)
    ax.set_xticks([np.log2(q) for q in TICKS],
                  labels=[f"{q:g}" for q in TICKS])
    ax.set_yticks([np.log2(q) for q in TICKS],
                  labels=[f"{q:g}" for q in TICKS])
    ax.set_xlabel("r_left = Δt_left / T_left (периодов стола)")
    ax.set_ylabel("r_right = Δt_right / T_right (периодов стола)")
    ax.set_title("Непрерывная карта режимов: r_left от r_right; точки не соединены",
                 loc="left", fontsize=11.5)
    ax.grid(False)
    ax.set_aspect("equal")
    ax.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.92)

    # Подписи кластеров без секторов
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
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.set_label("локальная плотность точек", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_continuous.svg")
    fig.savefig(PIC / "mode_map_continuous.png")
    plt.close(fig)

    # Линейный масштаб 0…5 — отдельный файл.
    lo, hi = 0.0, 5.0
    ml = (xr >= lo) & (xr <= hi) & (yr >= lo) & (yr <= hi)
    xl, yl = xr[ml], yr[ml]
    outl = int(np.sum(~ml))
    densl = np.zeros(len(xl), float)
    if len(xl) >= 10:
        kde = gaussian_kde(np.vstack([xl, yl]), bw_method=0.16)
        densl = kde(np.vstack([xl, yl]))
    fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=DPI)
    sc = ax.scatter(xl, yl, c=densl, s=22, cmap="magma",
                    edgecolor="none", alpha=0.78, zorder=3)
    ax.plot([lo, hi], [lo, hi], color="#222222", linewidth=1.1,
            linestyle="--", zorder=2,
            label="r_left = r_right (устойчивый режим)")
    for q in TICKS:
        ax.axvline(q, color="#6baed6", linewidth=0.7,
                   linestyle=":", zorder=1)
        ax.axhline(q, color="#6baed6", linewidth=0.7,
                   linestyle=":", zorder=1)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ticks_l = [0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
    ax.set_xticks(ticks_l, labels=[f"{t:g}" for t in ticks_l])
    ax.set_yticks(ticks_l, labels=[f"{t:g}" for t in ticks_l])
    ax.set_xlabel("r_left = Δt_left / T_left (периодов стола)")
    ax.set_ylabel("r_right = Δt_right / T_right (периодов стола)")
    ax.set_title("Непрерывная карта режимов, линейный масштаб; точки не соединены",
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
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.set_label("локальная плотность точек", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_continuous_linear.svg")
    fig.savefig(PIC / "mode_map_continuous_linear.png")
    plt.close(fig)
    for p in [FIG / "mode_map_continuous.svg", PIC / "mode_map_continuous.png",
              FIG / "mode_map_continuous_linear.svg", PIC / "mode_map_continuous_linear.png"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(f"точек в диапазоне: {len(lx)}; вне диапазона: {out}")


if __name__ == "__main__":
    main()
