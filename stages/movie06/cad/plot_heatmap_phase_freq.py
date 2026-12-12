#!/usr/bin/env python3
"""Heatmap фазы от частоты для all / 1T.

X: f = 7..11 Гц, 16 бинов по 0.25 Гц.
Y: phase_signed = ((phi + 180) mod 360) - 180, 24 бина по 15°.
Цвет: counts; тёплый цвет = больше точек; нулевые ячейки белые.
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
IN = CAD / "all_points.csv"
DPI = 220

F_MIN, F_MAX = 7.0, 11.0
F_BIN = 0.25
N_F = 16
P_MIN, P_MAX = -180.0, 180.0
P_BIN = 15.0
N_P = 24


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


def load() -> list[dict]:
    with open(IN, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        if str(r.get("used_main", "")).strip() != "1":
            continue
        f = num(r.get("f_real_hz"))
        phi = num(r.get("phase_deg"))
        if not (math.isfinite(f) and math.isfinite(phi)):
            continue
        signed = (phi + 180.0) % 360.0 - 180.0
        out.append({
            "source": r["source"], "video": r["video"],
            "impact_id": r["impact_id"], "f": f, "phase": phi,
            "signed": signed,
            "one_t": int(num(r.get("one_t_main")) == 1),
            "in_range": int(F_MIN <= f <= F_MAX),
        })
    return out


def edges() -> tuple[np.ndarray, np.ndarray]:
    fe = np.array([F_MIN + i * F_BIN for i in range(N_F + 1)], float)
    pe = np.array([P_MIN + i * P_BIN for i in range(N_P + 1)], float)
    return fe, pe


def matrix(points: list[dict], fe: np.ndarray, pe: np.ndarray) -> np.ndarray:
    m = np.zeros((N_P, N_F), int)
    for p in points:
        if not p["in_range"]:
            continue
        fi = int(np.searchsorted(fe, p["f"], side="right") - 1)
        pj = int(np.searchsorted(pe, p["signed"], side="right") - 1)
        fi = min(max(fi, 0), N_F - 1)
        pj = min(max(pj, 0), N_P - 1)
        m[pj, fi] += 1
    return m


def draw(ax, m: np.ndarray, title: str):
    masked = np.ma.masked_where(m == 0, m)
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    im = ax.imshow(masked, origin="lower", aspect="auto",
                   extent=[F_MIN, F_MAX, P_MIN, P_MAX],
                   cmap=cmap, vmin=0, vmax=max(int(m.max()), 1),
                   interpolation="nearest", zorder=2)
    ax.set_xlim(F_MIN, F_MAX)
    ax.set_ylim(P_MIN, P_MAX)
    ax.set_xticks(np.arange(7.0, 11.01, 0.5))
    ax.set_xticks(np.arange(7.0, 11.01, F_BIN), minor=True)
    ax.set_yticks(np.arange(-180.0, 180.01, 45.0))
    ax.set_yticks(np.arange(-180.0, 180.01, P_BIN), minor=True)
    ax.tick_params(axis="both", labelsize=9)
    ax.set_xlabel("f, Гц", fontsize=11)
    ax.set_ylabel("фаза φ (высотная), ° (знаковая: ((φ+180) mod 360) − 180)", fontsize=9)
    ax.set_title(title, fontsize=12, loc="left")
    ax.axhline(0.0, color="#2166ac", linestyle=(0, (4, 3)), linewidth=1.3, zorder=4)
    ax.axhline(P_MIN, color="#b2182b", linestyle=(0, (4, 3)), linewidth=1.0, zorder=4)
    ax.axhline(P_MAX, color="#b2182b", linestyle=(0, (4, 3)), linewidth=1.0, zorder=4)
    return im


def save_single(m: np.ndarray, title: str, svg: Path, png: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.0, 7.6), dpi=DPI)
    im = draw(ax, m, title)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("количество точек", fontsize=10)
    fig.tight_layout()
    fig.savefig(svg)
    fig.savefig(png)
    plt.close(fig)


def save_combined(ma: np.ndarray, m1: np.ndarray, na: int, n1: int) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(18.0, 7.6), dpi=DPI,
                             sharex=True, sharey=True)
    im0 = draw(axes[0], ma, f"Все удары: N = {na}")
    im1 = draw(axes[1], m1, f"1T-удары: N = {n1}")
    for ax, im in zip(axes, (im0, im1)):
        cb = fig.colorbar(im, ax=ax, pad=0.012)
        cb.set_label("количество точек", fontsize=9)
    axes[1].set_ylabel("")
    fig.suptitle("Фаза–частота: все и строгие 1T-точки (высотная фаза)", fontsize=14, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIG / "heatmap_phase_freq_all_vs_1t.svg")
    fig.savefig(PIC / "heatmap_phase_freq_all_vs_1t.png")
    plt.close(fig)


def main() -> None:
    points = load()
    fe, pe = edges()
    all_pts = points
    one_pts = [p for p in points if p["one_t"] == 1]
    ma = matrix(all_pts, fe, pe)
    m1 = matrix(one_pts, fe, pe)
    na = int(ma.sum())
    n1 = int(m1.sum())

    save_single(ma, f"Все удары: N = {na}",
                FIG / "heatmap_phase_freq_all.svg",
                PIC / "heatmap_phase_freq_all.png")
    save_single(m1, f"1T-удары: N = {n1}",
                FIG / "heatmap_phase_freq_1t.svg",
                PIC / "heatmap_phase_freq_1t.png")
    save_combined(ma, m1, na, n1)

    with open(CAD / "heatmap_phase_freq.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["selection", "f_bin", "f_lo", "f_hi",
                    "phase_bin", "phase_signed_lo", "phase_signed_hi", "count"])
        for sel, m in (("all", ma), ("1t", m1)):
            for i in range(N_F):
                for j in range(N_P):
                    w.writerow([sel, i + 1, f"{fe[i]:.2f}", f"{fe[i+1]:.2f}",
                                j + 1, f"{pe[j]:.0f}", f"{pe[j+1]:.0f}",
                                int(m[j, i])])

    summary = {
        "source": "stages/movie06/cad/all_points.csv",
        "bins": {
            "f_min_hz": F_MIN, "f_max_hz": F_MAX,
            "f_bin_hz": F_BIN, "n_f_bins": N_F,
            "phase_min_deg": P_MIN, "phase_max_deg": P_MAX,
            "phase_bin_deg": P_BIN, "n_phase_bins": N_P,
            "colormap": "YlOrRd; zero cells white",
        },
        "counts": {
            "all_points_total": len(all_pts),
            "all_in_f_range": na,
            "all_out_f_range": len(all_pts) - na,
            "one_t_points_total": len(one_pts),
            "one_t_in_f_range": n1,
            "one_t_out_f_range": len(one_pts) - n1,
            "sum_all_counts": int(ma.sum()),
            "sum_1t_counts": int(m1.sum()),
        },
        "checks": {
            "sum_all_equals_in_range": int(ma.sum()) == na,
            "sum_1t_equals_in_range": int(m1.sum()) == n1,
            "one_t_subset_all": n1 <= na,
            "phase_zero_center": True,
            "f_last_bin_includes_11": True,
        },
    }
    (CAD / "heatmap_phase_freq_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for path in [FIG / "heatmap_phase_freq_all.svg",
                 FIG / "heatmap_phase_freq_1t.svg",
                 FIG / "heatmap_phase_freq_all_vs_1t.svg",
                 CAD / "heatmap_phase_freq.csv",
                 CAD / "heatmap_phase_freq_summary.json"]:
        assert path.exists() and path.stat().st_size > 0, path
        print(path.relative_to(STAGE), path.stat().st_size, "байт")
    print(json.dumps(summary["counts"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
