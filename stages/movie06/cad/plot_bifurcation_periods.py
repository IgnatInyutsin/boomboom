#!/usr/bin/env python3
"""Бифуркационная диаграмма: период между ударами от Γ = Aω²/g.

Аналог measured bifurcation diagram из nldlab:
  X = Γ = A·ω²/g
  Y = время полёта между соседними ударами (реальное, с)

Источник: stages/movie06/cad/all_points.csv.
Используются used_main=1, конечные dt_right, A_mm, f_real_hz.
video6 исключён: там нет свободного полёта.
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
G = 9.81
K = 16.0
A_FIXED_M = 0.005  # фиксированная амплитуда: 5 мм (половина полного хода)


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
    points = []
    skipped = 0
    n_out_ratio = 0
    n_out_gamma = 0
    for r in rows:
        if r.get("used_main") != "1":
            skipped += 1
            continue
        if r.get("video") == "video6":
            skipped += 1
            continue
        A = num(r.get("A_mm"))
        f = num(r.get("f_real_hz"))
        dt = num(r.get("dt_right"))
        ratio = num(r.get("ratio_right"))
        if not (np.isfinite(f) and np.isfinite(dt)
                and f > 0 and dt > 0):
            skipped += 1
            continue
        # отбрасываем длинные пропуски/потерянные удары: только 0.1…4 периода
        if not (np.isfinite(ratio) and 0.1 <= ratio <= 4.0):
            n_out_ratio += 1
            continue
        gamma = A_FIXED_M * (2.0 * math.pi * f) ** 2 / G
        if gamma > 4.5:
            n_out_gamma += 1
            continue
        period_real = dt / K
        points.append(dict(
            video=r["video"], impact_id=r.get("impact_id", ""),
            gamma=gamma, period_real_s=period_real,
            period_video_s=dt, f_real_hz=f, A_mm=A,
            ratio_right=ratio,
        ))

    if not points:
        raise SystemExit("нет точек для бифуркационной диаграммы")

    g = np.array([p["gamma"] for p in points], float)
    y = np.array([p["period_real_s"] for p in points], float)
    fields = ["video", "impact_id", "gamma", "period_real_s",
              "period_video_s", "f_real_hz", "A_mm", "ratio_right"]
    with open(CAD / "bifurcation_periods.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in points:
            w.writerow({k: (f"{p[k]:.8f}" if isinstance(p[k], float)
                            and np.isfinite(p[k]) else p[k]) for k in fields})

    summary = dict(
        source="movie06/cad/all_points.csv",
        x="Gamma = A_fixed*omega^2/g, A_fixed=5 mm, omega=2*pi*f_real_hz",
        y="time between impacts, real seconds = dt_right/16",
        filter="used_main=1; 0.1<=ratio_right<=4.0; gamma<=4.5; A=5mm fixed; video6 excluded",
        n_points=len(points), n_skipped=skipped,
        n_out_ratio=n_out_ratio, n_out_gamma=n_out_gamma,
        gamma_min=float(g.min()), gamma_max=float(g.max()),
        period_real_min=float(y.min()), period_real_max=float(y.max()),
        per_video={},
    )
    for v in sorted({p["video"] for p in points}, key=lambda s: int(s[5:])):
        sub = [p for p in points if p["video"] == v]
        summary["per_video"][v] = dict(
            n=len(sub),
            gamma_min=float(min(p["gamma"] for p in sub)),
            gamma_max=float(max(p["gamma"] for p in sub)),
            period_min=float(min(p["period_real_s"] for p in sub)),
            period_max=float(max(p["period_real_s"] for p in sub)),
        )
    (CAD / "bifurcation_periods_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    fig, ax = plt.subplots(figsize=(11, 7.5), dpi=190)
    ax.scatter(g, y, s=16, color="#1f1f1f", alpha=0.45,
               edgecolor="none", zorder=3)
    ax.axvline(1.0, color="#777777", lw=0.9, ls=":", label="Γ = 1")
    ax.axvline(2.0, color="#777777", lw=1.0, ls="--",
               label="Γ ≈ 2 (ожидаемая бифуркация)")
    ax.set_xlabel("Γ = A·ω² / g")
    ax.set_ylabel("период между ударами, с (реальное время)")
    ax.set_title("Бифуркационная диаграмма: период между ударами от Γ", loc="left",
                 fontsize=12)
    ax.grid(True, color="#d0d0d0", lw=0.5, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", fontsize=8, frameon=True, framealpha=0.9)
    ax.text(0.01, 0.02,
            f"точек: {len(points)}; 0.1≤r≤4; Γ≤4.5; A=5 мм фикс.; "
            f"искл. {n_out_ratio + n_out_gamma}; video6 исключён",
            transform=ax.transAxes, fontsize=8, color="#444444")
    fig.tight_layout()
    fig.savefig(FIG / "bifurcation_periods.svg")
    fig.savefig(PIC / "bifurcation_periods.png")
    plt.close(fig)

    print(f"точек: {len(points)}, пропущено: {skipped}, "
          f"вне ratio: {n_out_ratio}, вне Γ: {n_out_gamma}")
    print(f"Γ: {g.min():.3f}…{g.max():.3f}")
    print(f"period real: {y.min():.4f}…{y.max():.4f} с")


if __name__ == "__main__":
    main()
