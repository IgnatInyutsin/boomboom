#!/usr/bin/env python3
"""Гистограмма Δφ = φ_i − φ_{i+1} для r_avg ≈ 1.

Отбор: |r_avg − 1| ≤ 0.10 (все тройки, без band-фильтра).
Дополнительно показаны phase candidates.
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
DPI = 220
RAVG = 1.0
RAVG_TOL = 0.10
BIN = 10.0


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
        if not (math.isfinite(ra) and abs(ra - RAVG) <= RAVG_TOL
                and math.isfinite(p0) and math.isfinite(p1)):
            continue
        rows.append({
            "video": r["video"],
            "r_avg": ra,
            "dphi": wrap_signed(p0 - p1),
            "candidate": int(num(r.get("phase_candidate")) == 1),
            "near_q": int(num(r.get("near_q")) == 1),
        })
    y = np.array([r["dphi"] for r in rows], float)
    c = np.array([r["candidate"] for r in rows], int)
    bins = np.arange(-180.0, 180.0 + BIN * 0.5, BIN)
    fig, ax = plt.subplots(figsize=(10.5, 6.4), dpi=DPI)
    ax.hist(y, bins=bins, color="#4c72b0", edgecolor="white",
            linewidth=0.4, alpha=0.9, label=f"все, N={len(rows)}")
    if c.sum():
        ax.hist(y[c == 1], bins=bins, color="#e66101", edgecolor="white",
                linewidth=0.4, alpha=0.65,
                label=f"phase candidate, N={int(c.sum())}")
    ax.axvline(0.0, color="#222222", linewidth=0.9)
    med = float(np.median(y))
    ax.axvline(med, color="#d62728", linewidth=1.2, linestyle="--",
               label=f"медиана {med:.1f}°")
    for xx in (-180, -90, 90, 180):
        ax.axvline(xx, color="#bbbbbb", linewidth=0.6, linestyle=":")
    ax.set_xlim(-180, 180)
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_xlabel("Δφ = φ_i − φ_{i+1}, °")
    ax.set_ylabel("количество троек")
    ax.set_title(f"Гистограмма Δφ при r_avg ≈ {RAVG:g} "
                 f"(|r_avg−{RAVG:g}| ≤ {RAVG_TOL:g})", loc="left")
    ax.grid(True, axis="y", color="#d8d8d8", linewidth=0.6)
    ax.set_axisbelow(True)
    absy = np.abs(y)
    ax.text(0.015, 0.975,
            f"N = {len(rows)}\n"
            f"|Δφ| < 10°: {np.mean(absy < 10):.1%}\n"
            f"|Δφ| > 20°: {np.mean(absy > 20):.1%}\n"
            f"Q25…Q75: {np.percentile(y, 25):.1f}…{np.percentile(y, 75):.1f}°",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(FIG / "hist_dphi_ravg1.svg")
    fig.savefig(PIC / "hist_dphi_ravg1.png")
    plt.close(fig)

    with open(CAD / "hist_dphi_ravg1.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["bin_lo", "bin_hi", "count_all", "count_candidate"])
        all_h, _ = np.histogram(y, bins=bins)
        cand_h, _ = np.histogram(y[c == 1], bins=bins)
        for i in range(len(bins) - 1):
            w.writerow([f"{bins[i]:.1f}", f"{bins[i+1]:.1f}",
                        int(all_h[i]), int(cand_h[i])])
    summary = {
        "source": "stages/movie06/cad/period2_check_all_triples.csv",
        "selection": f"|r_avg - {RAVG:g}| <= {RAVG_TOL:g}",
        "n_triples": len(rows),
        "n_phase_candidate": int(c.sum()),
        "n_near_q": int(sum(r["near_q"] for r in rows)),
        "bin_deg": BIN,
        "median_deg": med,
        "q25_deg": float(np.percentile(y, 25)),
        "q75_deg": float(np.percentile(y, 75)),
        "frac_abs_lt_10": float(np.mean(absy < 10)),
        "frac_abs_gt_20": float(np.mean(absy > 20)),
        "checks": {
            "positive": len(rows) > 0,
            "dphi_range": bool(np.all((y >= -180) & (y <= 180))),
        },
    }
    (CAD / "hist_dphi_ravg1_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "hist_dphi_ravg1.svg", PIC / "hist_dphi_ravg1.png",
              CAD / "hist_dphi_ravg1.csv",
              CAD / "hist_dphi_ravg1_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
