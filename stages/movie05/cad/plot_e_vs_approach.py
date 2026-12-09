#!/usr/bin/env python3
"""e от относительной скорости сближения для e < 1.

Источник — независимый пересчёт:
  stages/movie05/e_recalc_all/all_impacts.csv

Ось X: relative approach speed = v_table - v_ball_pre.
        approach_video, мм/с видео-времени; real = approach_video * k, k=16.
        На графике — real, м/с.
Ось Y: e.
Только точки с e < 1; события e >= 1 не наносятся.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

STAGE = Path(__file__).resolve().parents[1]
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
SRC = STAGE / "e_recalc_all" / "all_impacts.csv"
K = 16.0


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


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


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    rows = read_csv(SRC)
    used = []
    excluded = []
    for row in rows:
        e = num(row.get("e", ""))
        av = num(row.get("approach_video", ""))
        if not np.isfinite(e) or not np.isfinite(av):
            continue
        item = dict(
            video=row.get("video", ""),
            impact_id=row.get("id", ""),
            t_video=row.get("t_video", ""),
            t_real=row.get("t_real", ""),
            e=f"{e:.6f}",
            approach_video_mm_s=f"{av:.6f}",
            approach_real_m_s=f"{av * K / 1000.0:.6f}",
            sigma_e=row.get("sigma_e", ""),
        )
        (used if e < 1.0 else excluded).append(item)

    fields = ["video", "impact_id", "t_video", "t_real", "e",
              "approach_video_mm_s", "approach_real_m_s", "sigma_e"]
    write_csv(CAD / "e_vs_approach.csv", used, fields)

    videos = sorted({r["video"] for r in used}, key=lambda v: int(v[5:]) if v[5:].isdigit() else 0)
    cmap = plt.get_cmap("tab20")
    colors = {v: cmap(i % 20) for i, v in enumerate(videos)}

    fig, ax = plt.subplots(figsize=(11.8, 6.8))
    for v in videos:
        rr = [r for r in used if r["video"] == v]
        x = [num(r["approach_real_m_s"]) for r in rr]
        y = [num(r["e"]) for r in rr]
        ax.scatter(x, y, s=34, color=colors[v], edgecolor="white",
                   linewidth=0.35, alpha=0.9, zorder=3)

    ax.axhline(1.0, color="#777777", linewidth=1.0, linestyle=(0, (5, 3)),
               zorder=1)
    ax.set_xlabel("относительная скорость сближения, м/с (t_real, k=16)")
    ax.set_ylabel("коэффициент восстановления e")
    ax.set_title("e от относительной скорости сближения: только e < 1",
                 fontsize=12, loc="left")
    ax.set_ylim(0.0, 1.05)
    ax.grid(True, color="#c9c9c9", linewidth=0.6, alpha=0.75)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.text(
        0.99, 0.97,
        f"n = {len(used)}; исключено e ≥ 1: {len(excluded)}",
        transform=ax.transAxes, ha="right", va="top", fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                  edgecolor="#cccccc", alpha=0.9),
    )

    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=colors[v],
               markeredgecolor="white", linestyle="None", markersize=6,
               label=v)
        for v in videos
    ]
    handles.append(Line2D([0], [0], color="#777777", linewidth=1.0,
                          linestyle=(0, (5, 3)), label="e = 1"))
    ax.legend(handles=handles, loc="lower right", fontsize=6.8,
              ncol=2, frameon=True, framealpha=0.92)
    fig.text(
        0.012, 0.012,
        "Источник: e_recalc_all/all_impacts.csv; e<1; без аппроксимации.",
        fontsize=7.6, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(FIG / "e_vs_approach.svg")
    fig.savefig(PIC / "e_vs_approach.png", dpi=170)
    plt.close(fig)

    x = np.array([num(r["approach_real_m_s"]) for r in used], dtype=float)
    y = np.array([num(r["e"]) for r in used], dtype=float)
    summary = {
        "source": "e_recalc_all/all_impacts.csv",
        "filter": "e < 1",
        "k": K,
        "x": "approach_real = (v_table - v_ball_pre) * k / 1000, м/с",
        "n_total": len(rows),
        "n_used": len(used),
        "n_excluded_e_ge_1": len(excluded),
        "approach_real_m_s": {
            "min": float(x.min()) if x.size else None,
            "max": float(x.max()) if x.size else None,
            "median": float(np.median(x)) if x.size else None,
        },
        "e": {
            "min": float(y.min()) if y.size else None,
            "max": float(y.max()) if y.size else None,
            "median": float(np.median(y)) if y.size else None,
        },
        "per_video_n": {v: sum(r["video"] == v for r in used) for v in videos},
    }
    (CAD / "e_vs_approach_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    print(f"точек e<1: {len(used)}; исключено e>=1: {len(excluded)}")
    print(f"v_rel: {x.min():.3f}…{x.max():.3f} м/с, медиана {np.median(x):.3f}")
    print(f"e: {y.min():.3f}…{y.max():.3f}, медиана {np.median(y):.3f}")
    print("по видео:", summary["per_video_n"])


if __name__ == "__main__":
    main()
