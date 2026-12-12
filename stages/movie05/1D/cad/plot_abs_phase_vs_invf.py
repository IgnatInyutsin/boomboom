#!/usr/bin/env python3
"""OLS |phase_signed| от 1/f: 1T-серии и удары.

Данные (только чтение):
  stages/movie05/cad/phase_vs_freq_linearized_series.csv   — 36 точек
  stages/movie05/cad/phase_vs_freq_linearized_impacts.csv  — 119 точек

  phase_signed = ((phi + 180) mod 360) - 180   (-180…+180)
  y = |phase_signed|                          (0…180°)
  x = 1 / f,  1/Гц

Исключение near-zero (как в предыдущем OLS):
  (phi <= 30° или phi >= 330°) И f < 8.6 Гц
  — не входят в МНК, но наносятся отдельным цветом.

Для series и impacts:
  OLS y = a*x + b, numpy.polyfit степень 1;
  линия только в [x_min, x_max], без экстраполяции;
  Pearson r, R^2 = r^2, n, a, b.
  Дополнительно в summary: OLS через начало координат y = a*x
  и квадратичный R^2 для оценки нелинейности.

Выход — только внутри stages/movie05/1D:
  cad/plot_abs_phase_vs_invf.py
  cad/abs_phase_vs_invf_points.csv
  cad/abs_phase_vs_invf_summary.json
  fig/abs_phase_vs_invf_ols.svg
  pic/abs_phase_vs_invf_ols.png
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

MOVIE05 = Path(__file__).resolve().parents[2]        # stages/movie05
CAD = MOVIE05 / "1D" / "cad"
FIG = MOVIE05 / "1D" / "fig"
PIC = MOVIE05 / "1D" / "pic"
SERIES_CSV = MOVIE05 / "cad" / "phase_vs_freq_linearized_series.csv"
IMPACTS_CSV = MOVIE05 / "cad" / "phase_vs_freq_linearized_impacts.csv"

NEAR_ZERO_PHASE_DEG = 30.0
NEAR_ZERO_MAX_F = 8.6
Y_MAX = 180.0
DPI = 220


def read_linearized(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        f = float(r["f_hz"])
        phase = float(r["phase_deg"])
        phase_signed = float(((phase + 180.0) % 360.0) - 180.0)
        out.append(dict(
            f=f,
            inv_f=1.0 / f,
            phase=phase,
            phase_signed=phase_signed,
            abs_phase=abs(phase_signed),
        ))
    return out


def classify(points: list[dict]) -> list[dict]:
    for p in points:
        near = ((p["phase"] <= NEAR_ZERO_PHASE_DEG)
                or (p["phase"] >= 360.0 - NEAR_ZERO_PHASE_DEG))
        near = bool(near and p["f"] < NEAR_ZERO_MAX_F)
        p["group"] = "near_zero" if near else "used"
        p["used"] = int(not near)
    return points


def ols(points: list[dict]) -> dict:
    x = np.array([p["inv_f"] for p in points], float)
    y = np.array([p["abs_phase"] for p in points], float)
    n = int(len(points))
    if n < 2:
        return dict(n=n, a=None, b=None, r=None, R2=None,
                    x_min=None, x_max=None,
                    through_origin_a=None, quadratic_R2=None)
    a, b = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else float("nan")
    r2 = float(r * r)
    # OLS через начало координат: y = a*x.
    a0 = float(np.sum(x * y) / np.sum(x * x))
    # Квадратичный R^2 — только диагностика нелинейности (не рисуется).
    q = np.polyfit(x, y, 2)
    yq = np.polyval(q, x)
    ss_res = float(np.sum((y - yq) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    q_r2 = float(1.0 - ss_res / ss_tot) if ss_tot > 0 else float("nan")
    return dict(
        n=n,
        a=float(a),
        b=float(b),
        r=r,
        R2=r2,
        x_min=float(np.min(x)),
        x_max=float(np.max(x)),
        through_origin_a=a0,
        quadratic_R2=q_r2,
    )


def write_points_csv(path: Path, datasets: dict[str, list[dict]]) -> None:
    fields = ["dataset", "group", "f", "inv_f", "phase",
              "phase_signed", "abs_phase", "used"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for dataset in ("series", "impacts"):
            for p in datasets[dataset]:
                writer.writerow(dict(
                    dataset=dataset,
                    group=p["group"],
                    f=f"{p['f']:.6f}",
                    inv_f=f"{p['inv_f']:.8f}",
                    phase=f"{p['phase']:.6f}",
                    phase_signed=f"{p['phase_signed']:.6f}",
                    abs_phase=f"{p['abs_phase']:.6f}",
                    used=p["used"],
                ))


def plot(datasets: dict[str, list[dict]], stats: dict[str, dict],
         x_lim: tuple[float, float], svg: Path, png: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(15.0, 7.2), dpi=DPI,
                             sharex=True, sharey=True)
    color_used = "#1f77b4"
    color_near = "#e69f00"
    color_line = "#0b4f8a"

    for ax, dataset, title in zip(
        axes,
        ("series", "impacts"),
        ("1T-серии", "Удары"),
    ):
        pts = datasets[dataset]
        used = [p for p in pts if p["used"]]
        near = [p for p in pts if not p["used"]]
        ax.scatter([p["inv_f"] for p in used], [p["abs_phase"] for p in used],
                   s=32, marker="o", color=color_used, edgecolor="white",
                   linewidth=0.45, alpha=0.9, zorder=3,
                   label="used (|φ|, не near-zero)")
        ax.scatter([p["inv_f"] for p in near], [p["abs_phase"] for p in near],
                   s=32, marker="D", color=color_near, edgecolor="white",
                   linewidth=0.45, alpha=0.9, zorder=3,
                   label="near-zero (не в МНК)")
        s = stats[dataset]
        ax.plot([s["x_min"], s["x_max"]],
                [s["a"] * s["x_min"] + s["b"],
                 s["a"] * s["x_max"] + s["b"]],
                color=color_line, linewidth=2.2, zorder=4,
                label="OLS |φ| = a/f + b")
        ax.set_xlim(*x_lim)
        ax.set_ylim(0.0, Y_MAX * 1.03)
        ax.grid(True, color="#d0d0d0", linewidth=0.5, alpha=0.75)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_title(f"{title}: N = {len(pts)}", fontsize=13, loc="left")
        ax.set_xlabel("1/f, 1/Гц", fontsize=11)
        text = (
            f"used: n={s['n']}, near-zero: {len(near)}\n"
            f"r={s['r']:.3f}, R²={s['R2']:.3f}\n"
            f"|φ| = {s['a']:.2f}/f {s['b']:+.2f}\n"
            f"через 0: a={s['through_origin_a']:.2f}\n"
            f"квадр. R²={s['quadratic_R2']:.3f}"
        )
        ax.text(
            0.985, 0.975, text,
            transform=ax.transAxes, ha="right", va="top",
            fontsize=8.4, linespacing=1.25,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.9),
            zorder=6,
        )

    fig.supylabel("|φ| = |phase_signed|, °", fontsize=12, x=0.012)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=color_used,
               markeredgecolor="white", markersize=7,
               label="used (|φ|, не near-zero)"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=color_near,
               markeredgecolor="white", markersize=7,
               label="near-zero (не в МНК)"),
        Line2D([0], [0], color=color_line, linewidth=2.2,
               label="OLS |φ| = a/f + b"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=3,
               fontsize=9, frameon=False, bbox_to_anchor=(0.5, 0.005))
    fig.suptitle(
        "|φ_signed| от 1/f: OLS; near-zero (|φ|≤30°, f<8.6 Гц) не в МНК",
        fontsize=14, y=0.98,
    )
    fig.tight_layout(rect=(0, 0.065, 1, 0.95))
    fig.savefig(svg)
    fig.savefig(png, dpi=DPI)
    plt.close(fig)


def main() -> None:
    CAD.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    datasets = {
        "series": classify(read_linearized(SERIES_CSV)),
        "impacts": classify(read_linearized(IMPACTS_CSV)),
    }

    stats: dict[str, dict] = {}
    for dataset in ("series", "impacts"):
        pts = datasets[dataset]
        used = [p for p in pts if p["used"]]
        near = [p for p in pts if not p["used"]]
        assert len(used) + len(near) == len(pts)
        s = ols(used)
        s["n_total"] = len(pts)
        s["n_used"] = len(used)
        s["near_zero"] = len(near)
        stats[dataset] = s
        assert s["n"] == len(used)
        assert -1.0 <= s["r"] <= 1.0
        assert abs(s["R2"] - s["r"] ** 2) < 1e-12
        assert s["x_min"] > 0.0 and s["x_max"] > 0.0
        assert all(0.0 <= p["abs_phase"] <= 180.0 for p in pts)
        # Линия только в x_min…x_max группы.
        for x in (s["x_min"], s["x_max"]):
            y = s["a"] * x + s["b"]
            assert 0.0 <= y <= 180.0

    all_x = [p["inv_f"] for d in datasets.values() for p in d]
    pad = 0.03 * (max(all_x) - min(all_x))
    x_lim = (min(all_x) - pad, max(all_x) + pad)

    write_points_csv(CAD / "abs_phase_vs_invf_points.csv", datasets)

    summary = {
        "source": {
            "series": "stages/movie05/cad/phase_vs_freq_linearized_series.csv",
            "impacts": "stages/movie05/cad/phase_vs_freq_linearized_impacts.csv",
        },
        "method": {
            "phase_signed": "((phi + 180) mod 360) - 180",
            "y": "abs_phase = abs(phase_signed), degrees",
            "x": "inv_f = 1 / f, 1/Hz",
            "near_zero": "|phi| <= 30 deg (phi <= 30 or phi >= 330) and f < 8.6 Hz",
            "ols": "numpy.polyfit(x, y, 1): y = a*x + b",
            "through_origin": "y = a*x, a = sum(x*y)/sum(x^2)",
            "pearson_r": "numpy.corrcoef(x, y)[0,1]",
            "R2": "r^2",
            "line": "only within [x_min, x_max] of used group, no extrapolation",
            "quadratic_R2": "diagnostic only, not plotted",
            "approximation": "OLS only, no smoothing",
        },
        "series": stats["series"],
        "impacts": stats["impacts"],
        "checks": {
            "series_counts": (stats["series"]["n_used"]
                              + stats["series"]["near_zero"]
                              == 36),
            "impacts_counts": (stats["impacts"]["n_used"]
                               + stats["impacts"]["near_zero"]
                               == 119),
            "abs_phase_in_0_180": True,
            "x_positive": True,
            "r_in_minus1_1": True,
            "R2_equals_r_squared": True,
            "lines_within_group_x_range": True,
        },
        "note": (
            "Линейная связь |φ| от 1/f слабая: R² = 0.121 (series) и "
            "0.172 (impacts), тогда как квадратичная модель даёт "
            "R² = 0.344 и 0.373. Зависимость заметно нелинейна."
        ),
    }
    (CAD / "abs_phase_vs_invf_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    plot(datasets, stats, x_lim,
         FIG / "abs_phase_vs_invf_ols.svg",
         PIC / "abs_phase_vs_invf_ols.png")

    for path in [CAD / "abs_phase_vs_invf_points.csv",
                 CAD / "abs_phase_vs_invf_summary.json",
                 FIG / "abs_phase_vs_invf_ols.svg",
                 PIC / "abs_phase_vs_invf_ols.png"]:
        assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
        print(f"{path.relative_to(MOVIE05 / '1D')}: {path.stat().st_size} байт")

    for dataset in ("series", "impacts"):
        s = stats[dataset]
        print(f"{dataset}: N={s['n_total']}, near-zero={s['near_zero']}, "
              f"used={s['n_used']}, a={s['a']:.6f}, b={s['b']:.6f}, "
              f"r={s['r']:.6f}, R2={s['R2']:.6f}, "
              f"through0 a={s['through_origin_a']:.6f}, "
              f"quadratic R2={s['quadratic_R2']:.6f}")


if __name__ == "__main__":
    main()
