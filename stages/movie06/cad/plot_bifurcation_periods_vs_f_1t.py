#!/usr/bin/env python3
"""Бифуркационная диаграмма периодов ТОЛЬКО для строгого 1T.

Строгий 1T: оба соседних интервала |Δt/T−1|≤0.10
(колонка one_t_strict_main=1). Амплитуда фиксирована A=5 мм.

X: f = 16/T, Гц
Y: период между ударами, реальное время dt_right/16, с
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
K = 16.0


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
    for r in rows:
        if r.get("used_main") != "1" or r.get("video") == "video6":
            skipped += 1
            continue
        if r.get("one_t_strict_main") != "1":
            skipped += 1
            continue
        f = num(r.get("f_real_hz"))
        dt = num(r.get("dt_right"))
        if not (np.isfinite(f) and np.isfinite(dt) and f > 0 and dt > 0):
            skipped += 1
            continue
        points.append(dict(
            video=r["video"], impact_id=r.get("impact_id", ""),
            f_hz=f, period_real_s=dt / K, period_video_s=dt,
            ratio_left=num(r.get("ratio_left")),
            ratio_right=num(r.get("ratio_right")),
        ))
    if not points:
        raise SystemExit("нет строгих 1T-точек")

    f = np.array([p["f_hz"] for p in points], float)
    y = np.array([p["period_real_s"] for p in points], float)
    fields = ["video", "impact_id", "f_hz", "period_real_s",
              "period_video_s", "ratio_left", "ratio_right"]
    with open(CAD / "bifurcation_periods_vs_f_1t.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in points:
            w.writerow({k: (f"{p[k]:.8f}" if isinstance(p[k], float)
                            and np.isfinite(p[k]) else p[k]) for k in fields})

    summary = dict(
        source="movie06/cad/all_points.csv",
        selection="used_main=1 AND one_t_strict_main=1 (both sides 1T)",
        x="f_real_hz = 16/T_cycle, Гц",
        y="period between impacts, real seconds = dt_right/16",
        A_fixed_mm=5.0,
        n_points=len(points), n_skipped=skipped,
        f_min=float(f.min()), f_max=float(f.max()),
        period_real_min=float(y.min()), period_real_max=float(y.max()),
        per_video={},
    )
    for v in sorted({p["video"] for p in points}, key=lambda s: int(s[5:])):
        sub = [p for p in points if p["video"] == v]
        summary["per_video"][v] = dict(
            n=len(sub),
            f_min=float(min(p["f_hz"] for p in sub)),
            f_max=float(max(p["f_hz"] for p in sub)),
            period_min=float(min(p["period_real_s"] for p in sub)),
            period_max=float(max(p["period_real_s"] for p in sub)),
        )
    (CAD / "bifurcation_periods_vs_f_1t_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    fig, ax = plt.subplots(figsize=(10.5, 7.2), dpi=190)
    ax.scatter(f, y, s=34, color="#1f1f1f", alpha=0.72,
               edgecolor="white", linewidth=0.3, zorder=3)
    for q in (7, 8, 9, 10, 11):
        ax.axvline(q, color="#b0b0b0", lw=0.7, ls=":", zorder=1)
    ax.set_xlabel("f = 16/T, Гц")
    ax.set_ylabel("период между ударами, с (реальное время)")
    ax.set_title("Бифуркационная диаграмма периодов: только строгий 1T, A=5 мм",
                 loc="left", fontsize=11.5)
    ax.grid(True, color="#d0d0d0", lw=0.5, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.text(0.01, 0.02,
            f"точек: {len(points)}; оба соседних интервала 1T; video6 исключён",
            transform=ax.transAxes, fontsize=8, color="#444444")
    fig.tight_layout()
    fig.savefig(FIG / "bifurcation_periods_vs_f_1t.svg")
    fig.savefig(PIC / "bifurcation_periods_vs_f_1t.png")
    plt.close(fig)

    print(f"точек: {len(points)}, пропущено: {skipped}")
    print(f"f: {f.min():.3f}…{f.max():.3f} Гц")
    print(f"period real: {y.min():.4f}…{y.max():.4f} с")


if __name__ == "__main__":
    main()
