#!/usr/bin/env python3
"""Линеаризация строгого 1T: измеренный период между ударами от 1/f.

Для 1T ожидается:
    period_real ≈ 1 / f
То есть точки должны лежать около y=x (наклон 1, intercept 0).

Строится МНК y = a*x + b и опорная линия y=x.
"""
from __future__ import annotations

import csv
import json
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
IN = CAD / "bifurcation_periods_vs_f_1t.csv"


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
    rows = list(csv.DictReader(open(IN, encoding="utf-8-sig")))
    f = np.array([num(r.get("f_hz")) for r in rows], float)
    y = np.array([num(r.get("period_real_s")) for r in rows], float)
    ok = np.isfinite(f) & np.isfinite(y) & (f > 0) & (y > 0)
    f, y = f[ok], y[ok]
    x = 1.0 / f

    a, b = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    r2 = r * r
    resid = y - (a * x + b)
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    rel = float(np.median(np.abs(resid) / y))

    fig, ax = plt.subplots(figsize=(9.5, 7.0), dpi=190)
    ax.scatter(x, y, s=36, color="#1f1f1f", alpha=0.72,
               edgecolor="white", linewidth=0.3, zorder=4,
               label="строгий 1T")
    xx = np.linspace(x.min(), x.max(), 200)
    ax.plot(xx, a * xx + b, color="#d62728", lw=1.8, zorder=5,
            label=f"МНК: y={a:.4f}x+{b:.4f}")
    ax.plot(xx, xx, color="#1f77b4", lw=1.2, ls="--", zorder=3,
            label="ожидание 1T: y=x")
    ax.set_xlabel("1/f, с")
    ax.set_ylabel("измеренный период между ударами, с")
    ax.set_title("Строгий 1T, линеаризация периода: period = 1/f",
                 loc="left", fontsize=11.5)
    ax.grid(True, color="#d0d0d0", lw=0.5, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=8, frameon=True, framealpha=0.92)
    ax.text(0.99, 0.02,
            f"n={len(x)}; a={a:.4f}; b={b:.5f}; r={r:.4f}; R²={r2:.4f}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                      edgecolor="#cccccc", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / "bifurcation_periods_vs_f_1t_linear.svg")
    fig.savefig(PIC / "bifurcation_periods_vs_f_1t_linear.png")
    plt.close(fig)

    summary = dict(
        source="bifurcation_periods_vs_f_1t.csv",
        selection="strict 1T (both sides), A=5 mm fixed",
        x="1/f, s",
        y="period between impacts, real seconds",
        n=len(x),
        slope=float(a), intercept=float(b),
        pearson_r=r, r2=r2, rmse_s=rmse,
        median_relative_residual=rel,
        expected="period = 1/f (slope 1, intercept 0)",
    )
    (CAD / "bifurcation_periods_vs_f_1t_linear_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
