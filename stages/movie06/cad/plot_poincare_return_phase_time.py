#!/usr/bin/env python3
"""Return map по ВРЕМЯ-ФАЗЕ и сравнение гистограмм height/time phase.

Вход: cad/all_points.csv (movie04, used_main=1).
Выход:
  fig/poincare_return_phase_time.svg
  pic/poincare_return_phase_time.png
  cad/poincare_return_phase_time.csv
  cad/poincare_return_phase_time_summary.json
  fig/poincare_phase_hist_compare.svg
  pic/poincare_phase_hist_compare.png
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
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
DIAG_TOL = 10.0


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
    rows = list(csv.DictReader(open(IN, encoding="utf-8")))
    out = []
    for r in rows:
        if r.get("source") != "movie04":
            continue
        if r.get("used_main", "").strip() != "1":
            continue
        ph = num(r.get("phase_time_deg"))
        ph_h = num(r.get("phase_deg"))
        t = num(r.get("t_video"))
        if not (math.isfinite(ph) and math.isfinite(t)):
            continue
        out.append({
            "video": r["video"],
            "impact_id": r["impact_id"],
            "t_video": t,
            "phase": ph % 360.0,
            "phase_height": ph_h % 360.0 if math.isfinite(ph_h) else float("nan"),
            "one_t": int(num(r.get("one_t_main")) == 1),
        })
    return out


def build(rows: list[dict]) -> list[dict]:
    by_video = defaultdict(list)
    for r in rows:
        by_video[r["video"]].append(r)
    pairs = []
    for video in sorted(by_video, key=lambda v: int(v[5:])):
        rs = sorted(by_video[video], key=lambda r: r["t_video"])
        for a, b in zip(rs, rs[1:]):
            d = (b["phase"] - a["phase"] + 180.0) % 360.0 - 180.0
            pairs.append({
                "video": video,
                "impact_id": a["impact_id"],
                "impact_id_next": b["impact_id"],
                "t_video": a["t_video"],
                "t_video_next": b["t_video"],
                "dt": b["t_video"] - a["t_video"],
                "phase_i": a["phase"],
                "phase_next": b["phase"],
                "dphi": d,
                "one_t": a["one_t"],
            })
    return pairs


def plot_return(pairs: list[dict]) -> dict:
    x = np.array([p["phase_i"] for p in pairs], float)
    y = np.array([p["phase_next"] for p in pairs], float)
    one = np.array([p["one_t"] for p in pairs], int)
    d = np.array([p["dphi"] for p in pairs], float)
    fig, ax = plt.subplots(figsize=(9.5, 8.2), dpi=DPI)
    ax.scatter(x[one == 0], y[one == 0], s=22, color="#1f4e79",
               alpha=0.55, edgecolor="none", zorder=3,
               label=f"остальные, n={int(np.sum(one == 0))}")
    ax.scatter(x[one == 1], y[one == 1], s=30, color="#e66101",
               alpha=0.9, edgecolor="white", linewidth=0.3, zorder=4,
               label=f"1T, n={int(np.sum(one == 1))}")
    ax.plot([0, 360], [0, 360], color="#222222", linewidth=1.1,
            linestyle="--", zorder=2, label="φ_{i+1} = φ_i (1T)")
    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_xticks(np.arange(0, 361, 45))
    ax.set_yticks(np.arange(0, 361, 45))
    ax.set_xlabel("φ_i, ° (время-фаза текущего удара)")
    ax.set_ylabel("φ_{i+1}, ° (время-фаза следующего удара)")
    ax.set_title("Return map по время-фазе: φ_{i+1} от φ_i; точки не соединены",
                 loc="left", fontsize=11.5)
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", fontsize=8.5, frameon=True, framealpha=0.92)
    frac = float(np.mean(np.abs(d) < DIAG_TOL))
    frac_one = float(np.mean(np.abs(d[one == 1]) < DIAG_TOL))
    ax.text(0.985, 0.02,
            f"N = {len(pairs)}\n"
            f"|Δφ| < {DIAG_TOL:g}°: {frac:.1%}\n"
            f"1T: {frac_one:.1%} при |Δφ|<{DIAG_TOL:g}°\n"
            f"медиана |Δφ| = {np.median(np.abs(d)):.2f}°",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    fig.tight_layout()
    fig.savefig(FIG / "poincare_return_phase_time.svg")
    fig.savefig(PIC / "poincare_return_phase_time.png")
    plt.close(fig)
    return {
        "n_pairs": len(pairs),
        "frac_abs_dphi_lt_10": frac,
        "median_abs_dphi": float(np.median(np.abs(d))),
        "p95_abs_dphi": float(np.percentile(np.abs(d), 95)),
        "one_t_frac_abs_dphi_lt_10": frac_one,
        "one_t_median_abs_dphi": float(np.median(np.abs(d[one == 1]))),
        "other_frac_abs_dphi_lt_10": float(np.mean(np.abs(d[one == 0]) < DIAG_TOL)),
        "other_median_abs_dphi": float(np.median(np.abs(d[one == 0]))),
    }


def plot_hist_compare(rows: list[dict]) -> dict:
    h = np.array([r["phase_height"] for r in rows if math.isfinite(r["phase_height"])], float)
    t = np.array([r["phase"] for r in rows], float)
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 5.2), dpi=DPI,
                             sharex=True, sharey=True)
    bins = np.arange(0, 361, 15)
    for ax, vals, title in zip(axes, (h, t),
                               ("Высотная фаза (h/A)", "Время-фаза")):
        ax.hist(vals, bins=bins, color="#4c72b0", edgecolor="white",
                linewidth=0.4, alpha=0.9)
        ax.axvline(90, color="#b2182b", linewidth=1.2, linestyle="--")
        ax.axvline(270, color="#b2182b", linewidth=1.2, linestyle="--")
        n90 = int(np.sum(np.abs(vals - 90) < 5))
        n270 = int(np.sum(np.abs(vals - 270) < 5))
        ax.set_title(f"{title}; N = {len(vals)}", loc="left", fontsize=10.5)
        ax.text(0.98, 0.95,
                f"90°±5°: {n90}\n270°±5°: {n270}",
                transform=ax.transAxes, ha="right", va="top", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                          edgecolor="#cccccc", alpha=0.9))
        ax.set_xlabel("фаза, °")
        ax.set_ylabel("количество ударов")
        ax.grid(True, axis="y", color="#e0e0e0", linewidth=0.6)
    fig.suptitle("Сравнение распределения фаз: высотная vs время-фаза", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIG / "poincare_phase_hist_compare.svg")
    fig.savefig(PIC / "poincare_phase_hist_compare.png")
    plt.close(fig)
    return {
        "n_height": int(len(h)),
        "n_time": int(len(t)),
        "height_90_pm5": int(np.sum(np.abs(h - 90) < 5)),
        "height_270_pm5": int(np.sum(np.abs(h - 270) < 5)),
        "time_90_pm5": int(np.sum(np.abs(t - 90) < 5)),
        "time_270_pm5": int(np.sum(np.abs(t - 270) < 5)),
    }


def main() -> None:
    rows = load()
    pairs = build(rows)
    stats = plot_return(pairs)
    hist = plot_hist_compare(rows)
    with open(CAD / "poincare_return_phase_time.csv", "w", newline="",
              encoding="utf-8") as fh:
        fields = ["video", "impact_id", "impact_id_next", "t_video",
                  "t_video_next", "dt", "phase_i", "phase_next", "dphi", "one_t"]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in pairs:
            w.writerow({k: (f"{p[k]:.6f}" if isinstance(p[k], float) else p[k])
                        for k in fields})
    summary = {
        "source": "stages/movie06/cad/all_points.csv",
        "phase": "phase_time_deg (time-based phase, not height-based)",
        "selection": "source=movie04, used_main=1",
        "n_impacts": len(rows),
        "n_pairs": stats["n_pairs"],
        "diag_tol_deg": DIAG_TOL,
        **{k: v for k, v in stats.items() if k != "n_pairs"},
        "hist_compare": hist,
        "checks": {
            "pairs_eq_impacts_minus_videos": len(pairs) == len(rows) - len({p["video"] for p in pairs}),
            "no_nan": all(math.isfinite(p["dphi"]) for p in pairs),
        },
    }
    (CAD / "poincare_return_phase_time_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "poincare_return_phase_time.svg",
              PIC / "poincare_return_phase_time.png",
              FIG / "poincare_phase_hist_compare.svg",
              PIC / "poincare_phase_hist_compare.png",
              CAD / "poincare_return_phase_time.csv",
              CAD / "poincare_return_phase_time_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
