#!/usr/bin/env python3
"""Δφ = φ(i+1) − φ(i) от r_avg для ВСЕХ троек.

Показывает, есть ли промежуточные сдвиги фазы между ударами:
не только около 0/±180, но и любые значения.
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
DPI = 200
QS = (0.5, 1.0, 2.0, 4.0)
TICKS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)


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
    rows = []
    for r in csv.DictReader(open(IN, encoding="utf-8")):
        ra = num(r.get("r_avg"))
        p0 = num(r.get("phase_i"))
        p1 = num(r.get("phase_i1"))
        if not (math.isfinite(ra) and math.isfinite(p0) and math.isfinite(p1)
                and ra > 0):
            continue
        rows.append({
            "video": r["video"], "r_avg": ra,
            "dphi": wrap_signed(p1 - p0),
            "candidate": int(num(r.get("phase_candidate")) == 1),
            "near_q": int(num(r.get("near_q")) == 1),
        })
    x = np.log2(np.array([r["r_avg"] for r in rows], float))
    y = np.array([r["dphi"] for r in rows], float)
    cand = np.array([r["candidate"] for r in rows], int)
    near = np.array([r["near_q"] for r in rows], int)
    strict = (cand == 1) & (near == 1)
    xlo, xhi = -2.5, 4.5

    fig = plt.figure(figsize=(14.0, 7.4), dpi=DPI)
    gs = fig.add_gridspec(1, 2, width_ratios=[2.6, 1.0], wspace=0.22)
    ax = fig.add_subplot(gs[0, 0])
    ax.scatter(x, y, s=11, color="#888888", alpha=0.32,
               edgecolor="none", zorder=2, label=f"все тройки, N={len(rows)}")
    ax.scatter(x[cand == 1], y[cand == 1], s=28, color="#e66101",
               alpha=0.9, edgecolor="none", zorder=3,
               label=f"phase candidate, N={int(cand.sum())}")
    ax.scatter(x[strict], y[strict], s=55, facecolor="none",
               edgecolor="#b2182b", linewidth=1.1, zorder=4,
               label=f"candidate + near q, N={int(strict.sum())}")
    for q in QS:
        ax.axvline(np.log2(q), color="#2166ac", linewidth=0.7,
                   linestyle=":")
    for yy in (-180, -90, 0, 90, 180):
        ax.axhline(yy, color="#999999", linewidth=0.6,
                   linestyle="-" if yy == 0 else ":")
    for yy in (-20, 20):
        ax.axhline(yy, color="#bbbbbb", linewidth=0.6, linestyle="--")
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(-180, 180)
    ax.set_xticks([np.log2(q) for q in TICKS],
                  labels=[f"{q:g}" for q in TICKS])
    ax.set_yticks([-180, -90, 0, 90, 180])
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("Δφ = φ(i+1) − φ(i), °")
    ax.set_title("Все тройки: сдвиг фазы между соседними ударами",
                 loc="left", fontsize=10.5)
    ax.grid(True, color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5, loc="upper right")

    ax = fig.add_subplot(gs[0, 1])
    bins = np.arange(-180, 181, 10)
    ax.hist(y, bins=bins, color="#9ecae1", edgecolor="white",
            linewidth=0.3, label="все")
    ax.hist(y[cand == 1], bins=bins, color="#e66101", alpha=0.65,
            edgecolor="white", linewidth=0.3, label="candidate")
    ax.axvline(0, color="#666666", linewidth=0.8)
    ax.set_xlim(-180, 180)
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_xlabel("Δφ, °")
    ax.set_ylabel("число троек")
    ax.set_title("Распределение Δφ", loc="left", fontsize=10.5)
    ax.grid(True, axis="y", color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5)

    fig.suptitle("Δφ = φ(i+1) − φ(i) от r_avg: все тройки, без отсева по q",
                 fontsize=12.5, y=0.98)
    fig.subplots_adjust(top=0.90, bottom=0.10, left=0.07, right=0.98,
                        wspace=0.22)
    fig.savefig(FIG / "phase_step_vs_ravg.svg")
    fig.savefig(PIC / "phase_step_vs_ravg.png")
    plt.close(fig)

    absy = np.abs(y)
    summary = {
        "source": "stages/movie06/cad/period2_check_all_triples.csv",
        "x": "r_avg",
        "y": "phi(i+1)-phi(i) wrapped to [-180,180]",
        "n_triples": len(rows),
        "n_phase_candidate": int(cand.sum()),
        "n_candidate_near_q": int(strict.sum()),
        "dphi_quantiles_deg": {
            "p05": float(np.percentile(y, 5)),
            "p25": float(np.percentile(y, 25)),
            "median": float(np.percentile(y, 50)),
            "p75": float(np.percentile(y, 75)),
            "p95": float(np.percentile(y, 95)),
        },
        "frac_abs_dphi_lt_10": float(np.mean(absy < 10)),
        "frac_abs_dphi_gt_20": float(np.mean(absy > 20)),
        "frac_intermediate_20_160": float(np.mean((absy > 20) & (absy < 160))),
        "checks": {
            "dphi_range": bool(np.all((y >= -180) & (y <= 180))),
            "candidate_subset": bool(np.all(cand[strict] == 1)),
        },
    }
    (CAD / "phase_step_vs_ravg_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "phase_step_vs_ravg.svg", PIC / "phase_step_vs_ravg.png",
              CAD / "phase_step_vs_ravg_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
