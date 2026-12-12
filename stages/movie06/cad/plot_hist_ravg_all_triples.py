#!/usr/bin/env python3
"""Отдельная гистограмма: число троек от r_avg (все тройки)."""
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
DPI = 220
LO, HI, STEP = -2.5, 4.5, 0.25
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


def main() -> None:
    vals = []
    for r in csv.DictReader(open(IN, encoding="utf-8")):
        ra = num(r.get("r_avg"))
        if math.isfinite(ra) and ra > 0:
            vals.append(ra)
    x = np.log2(np.array(vals, float))
    bins = np.arange(LO, HI + STEP * 0.5, STEP)
    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=DPI)
    n, _, patches = ax.hist(x, bins=bins, color="#4c72b0",
                            edgecolor="white", linewidth=0.35, alpha=0.9,
                            label=f"все тройки, N={len(vals)}")
    for q in QS:
        ax.axvline(np.log2(q), color="#b2182b", linewidth=1.0,
                   linestyle="--", zorder=4)
        ax.text(np.log2(q), ax.get_ylim()[1] * 0.97, f"{q:g}T",
                ha="center", va="top", fontsize=8, color="#b2182b")
    ax.set_xlim(LO, HI)
    ax.set_xticks([np.log2(q) for q in TICKS],
                  labels=[f"{q:g}" for q in TICKS])
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("количество троек")
    ax.set_title("Гистограмма числа троек от r_avg, все тройки",
                 loc="left")
    ax.grid(True, axis="y", color="#d8d8d8", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG / "hist_ravg_all_triples.svg")
    fig.savefig(PIC / "hist_ravg_all_triples.png")
    plt.close(fig)

    with open(CAD / "hist_ravg_all_triples.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["log2_lo", "log2_hi", "r_avg_lo", "r_avg_hi", "count"])
        for i in range(len(bins) - 1):
            w.writerow([f"{bins[i]:.3f}", f"{bins[i+1]:.3f}",
                        f"{2 ** bins[i]:.6f}", f"{2 ** bins[i+1]:.6f}",
                        int(n[i])])
    summary = {
        "source": "stages/movie06/cad/period2_check_all_triples.csv",
        "x": "log2(r_avg)",
        "n_triples": len(vals),
        "r_avg_min": float(np.min(vals)),
        "r_avg_max": float(np.max(vals)),
        "r_avg_median": float(np.median(vals)),
        "log2_range": [LO, HI],
        "log2_bin": STEP,
        "checks": {
            "sum_counts": int(n.sum()) == len(vals),
            "positive": len(vals) > 0,
        },
    }
    (CAD / "hist_ravg_all_triples_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "hist_ravg_all_triples.svg",
              PIC / "hist_ravg_all_triples.png",
              CAD / "hist_ravg_all_triples.csv",
              CAD / "hist_ravg_all_triples_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
