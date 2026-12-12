#!/usr/bin/env python3
"""Тепловые карты с частотой по второй оси (y).

Слева:  r_avg × f_real, все тройки.
Справа: Δφ=φ_i−φ_{i+1} × f_real при r_avg≈1 (|r_avg−1|≤0.1).
Цвет — количество троек. Нулевые ячейки белые.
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
IN = CAD / "period2_check_all_triples.csv"
ALL_POINTS = CAD / "all_points.csv"
DPI = 220
F_MIN, F_MAX, F_BIN = 6.0, 12.0, 0.25
X_LO, X_HI, X_STEP = -2.5, 4.5, 0.25
D_MIN, D_MAX, D_BIN = -180.0, 180.0, 10.0
RAVG, RAVG_TOL = 1.0, 0.10
QTICKS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)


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


def wrap_signed(a: float) -> float:
    return (a + 180.0) % 360.0 - 180.0


def main() -> None:
    fmap = {}
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8")):
        if r.get("source") != "movie04":
            continue
        f = num(r.get("f_real_hz"))
        if math.isfinite(f):
            fmap[(r["video"], r["impact_id"])] = f
    rows = []
    for r in csv.DictReader(open(IN, encoding="utf-8")):
        ra = num(r.get("r_avg"))
        p0, p1 = num(r.get("phase_i")), num(r.get("phase_i1"))
        fs = [fmap.get((r["video"], r[k]))
              for k in ("id_i", "id_i1", "id_i2")]
        fs = [x for x in fs if x is not None and math.isfinite(x)]
        if not (math.isfinite(ra) and math.isfinite(p0)
                and math.isfinite(p1) and fs):
            continue
        rows.append({
            "video": r["video"], "r_avg": ra,
            "dphi": wrap_signed(p0 - p1),
            "f": float(np.mean(fs)),
        })

    all_rows = rows
    near = [r for r in rows if abs(r["r_avg"] - RAVG) <= RAVG_TOL]
    xedges = np.arange(X_LO, X_HI + X_STEP * 0.5, X_STEP)
    dedges = np.arange(D_MIN, D_MAX + D_BIN * 0.5, D_BIN)
    fedges = np.arange(F_MIN, F_MAX + F_BIN * 0.5, F_BIN)

    lx = np.log2(np.array([r["r_avg"] for r in all_rows], float))
    lf = np.array([r["f"] for r in all_rows], float)
    lmask = (lx >= X_LO) & (lx <= X_HI) & (lf >= F_MIN) & (lf <= F_MAX)
    h_left, _, _ = np.histogram2d(lx[lmask], lf[lmask],
                                  bins=(xedges, fedges))

    dx = np.array([r["dphi"] for r in near], float)
    df = np.array([r["f"] for r in near], float)
    dmask = (dx >= D_MIN) & (dx <= D_MAX) & (df >= F_MIN) & (df <= F_MAX)
    h_right, _, _ = np.histogram2d(dx[dmask], df[dmask],
                                   bins=(dedges, fedges))

    fig, axes = plt.subplots(1, 2, figsize=(15.5, 6.2), dpi=DPI,
                             sharey=True)
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    ax = axes[0]
    masked = np.ma.masked_where(h_left.T == 0, h_left.T)
    im0 = ax.imshow(masked, origin="lower", aspect="auto",
                    extent=[X_LO, X_HI, F_MIN, F_MAX], cmap=cmap,
                    vmin=0, vmax=max(int(h_left.max()), 1),
                    interpolation="nearest")
    for q in QTICKS:
        ax.axvline(np.log2(q), color="#2166ac", linewidth=0.7,
                   linestyle=":")
    ax.set_xticks([np.log2(q) for q in QTICKS],
                  labels=[f"{q:g}" for q in QTICKS])
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("f_real, Гц")
    ax.set_title(f"r_avg × f: все тройки, N={len(all_rows)}",
                 loc="left", fontsize=10.5)
    cb0 = fig.colorbar(im0, ax=ax, pad=0.015)
    cb0.set_label("количество троек", fontsize=8.5)

    ax = axes[1]
    masked = np.ma.masked_where(h_right.T == 0, h_right.T)
    im1 = ax.imshow(masked, origin="lower", aspect="auto",
                    extent=[D_MIN, D_MAX, F_MIN, F_MAX], cmap=cmap,
                    vmin=0, vmax=max(int(h_right.max()), 1),
                    interpolation="nearest")
    ax.axvline(0.0, color="#333333", linewidth=0.8)
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_xlabel("Δφ = φ_i − φ_{i+1}, °")
    ax.set_title(f"Δφ × f при r_avg≈1, N={len(near)}",
                 loc="left", fontsize=10.5)
    cb1 = fig.colorbar(im1, ax=ax, pad=0.015)
    cb1.set_label("количество троек", fontsize=8.5)

    fig.suptitle("Тепловые карты с частотой по второй оси: "
                 f"f = {F_MIN:g}…{F_MAX:g} Гц, бины {F_BIN:g} Гц",
                 fontsize=12.5, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIG / "heatmap_ravg_dphi_freq.svg")
    fig.savefig(PIC / "heatmap_ravg_dphi_freq.png")
    plt.close(fig)

    with open(CAD / "heatmap_ravg_dphi_freq.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["panel", "x_bin", "x_lo", "x_hi",
                    "f_bin", "f_lo", "f_hi", "count"])
        for i in range(len(xedges) - 1):
            for j in range(len(fedges) - 1):
                w.writerow(["r_avg", i + 1, f"{xedges[i]:.3f}",
                            f"{xedges[i+1]:.3f}", j + 1,
                            f"{fedges[j]:.2f}", f"{fedges[j+1]:.2f}",
                            int(h_left[i, j])])
        for i in range(len(dedges) - 1):
            for j in range(len(fedges) - 1):
                w.writerow(["dphi_ravg1", i + 1, f"{dedges[i]:.0f}",
                            f"{dedges[i+1]:.0f}", j + 1,
                            f"{fedges[j]:.2f}", f"{fedges[j+1]:.2f}",
                            int(h_right[i, j])])

    summary = {
        "source": "stages/movie06/cad/period2_check_all_triples.csv + f_real_hz",
        "left": {"x": "r_avg", "y": "f_real", "n": len(all_rows),
                 "n_in_range": int(lmask.sum())},
        "right": {"x": "phi_i-phi_i+1", "y": "f_real",
                  "selection": f"|r_avg-1|<=0.1", "n": len(near),
                  "n_in_range": int(dmask.sum())},
        "bins": {"f": [F_MIN, F_MAX, F_BIN],
                 "r_avg_log2": [X_LO, X_HI, X_STEP],
                 "dphi_deg": [D_MIN, D_MAX, D_BIN]},
        "checks": {
            "left_counts": int(h_left.sum()) == int(lmask.sum()),
            "right_counts": int(h_right.sum()) == int(dmask.sum()),
        },
    }
    (CAD / "heatmap_ravg_dphi_freq_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "heatmap_ravg_dphi_freq.svg",
              PIC / "heatmap_ravg_dphi_freq.png",
              CAD / "heatmap_ravg_dphi_freq.csv",
              CAD / "heatmap_ravg_dphi_freq_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
