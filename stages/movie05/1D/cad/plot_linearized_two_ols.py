#!/usr/bin/env python3
"""OLS cos(phi) от 1/f^2: 1T-серии и удары, upper/lower + near-zero.

Данные (только чтение):
  stages/movie05/cad/phase_vs_freq_linearized_series.csv   — 36 точек
  stages/movie05/cad/phase_vs_freq_linearized_impacts.csv  — 119 точек

  x = inv_f2 = 1/f^2
  y = cos_phase = cos(phi)

Исключение «нулевой» группы:
  near_zero, если |phi| <= 30° (phi <= 30 или phi >= 330) И f < 8.6 Гц.
  Эти точки НЕ входят в МНК, но наносятся отдельным цветом.

Остальные:
  upper: cos_phi >= 0;
  lower: cos_phi <  0.

Для каждой панели и группы upper/lower:
  y = a*x + b  (numpy.polyfit, степень 1);
  линия только в [x_min, x_max] группы, без экстраполяции;
  Pearson r, R^2 = r^2, n, a, b.

combined_r — Pearson r по всем used-точкам (upper+lower) панели,
без отдельной линии.

Выход — только внутри stages/movie05/1D:
  cad/plot_linearized_two_ols.py
  cad/linearized_two_ols_points.csv
  cad/linearized_two_ols_summary.json
  fig/cos_phase_vs_invf2_two_ols.svg
  pic/cos_phase_vs_invf2_two_ols.png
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
Y_LIM = 1.05
DPI = 220


def read_linearized(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        out.append(dict(
            f=float(r["f_hz"]),
            inv_f2=float(r["inv_f2"]),
            phase=float(r["phase_deg"]),
            cos=float(r["cos_phase"]),
        ))
    return out


def classify(points: list[dict]) -> list[dict]:
    for p in points:
        near = ((p["phase"] <= NEAR_ZERO_PHASE_DEG)
                or (p["phase"] >= 360.0 - NEAR_ZERO_PHASE_DEG))
        near = bool(near and p["f"] < NEAR_ZERO_MAX_F)
        if near:
            group = "near_zero"
        elif p["cos"] >= 0.0:
            group = "upper"
        else:
            group = "lower"
        p["group"] = group
        p["used"] = int(group != "near_zero")
    return points


def ols(points: list[dict]) -> dict:
    x = np.array([p["inv_f2"] for p in points], float)
    y = np.array([p["cos"] for p in points], float)
    n = int(len(points))
    if n < 2:
        return dict(n=n, a=None, b=None, r=None, R2=None,
                    x_min=None, x_max=None)
    a, b = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else float("nan")
    r2 = float(r * r)
    return dict(
        n=n,
        a=float(a),
        b=float(b),
        r=r,
        R2=r2,
        x_min=float(np.min(x)),
        x_max=float(np.max(x)),
    )


def combined_r(points: list[dict]) -> float:
    x = np.array([p["inv_f2"] for p in points], float)
    y = np.array([p["cos"] for p in points], float)
    if len(points) < 2 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def write_points_csv(path: Path, datasets: dict[str, list[dict]]) -> None:
    fields = ["dataset", "group", "f", "inv_f2", "phase", "cos", "used"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for dataset in ("series", "impacts"):
            for p in datasets[dataset]:
                writer.writerow(dict(
                    dataset=dataset,
                    group=p["group"],
                    f=f"{p['f']:.6f}",
                    inv_f2=f"{p['inv_f2']:.8f}",
                    phase=f"{p['phase']:.6f}",
                    cos=f"{p['cos']:.8f}",
                    used=p["used"],
                ))


def plot(datasets: dict[str, list[dict]], stats: dict[str, dict],
         x_lim: tuple[float, float], svg: Path, png: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(16.0, 7.6), dpi=DPI,
                             sharex=True, sharey=True)
    colors = {
        "upper": "#1f77b4",
        "lower": "#d62728",
        "near_zero": "#e69f00",
    }
    line_colors = {"upper": "#0b4f8a", "lower": "#8c1b1b"}
    markers = {"upper": "o", "lower": "s", "near_zero": "D"}
    labels = {
        "upper": "upper: cos φ ≥ 0",
        "lower": "lower: cos φ < 0",
        "near_zero": "near-zero (не в МНК)",
    }

    for ax, dataset, title in zip(
        axes,
        ("series", "impacts"),
        ("1T-серии", "Удары"),
    ):
        pts = datasets[dataset]
        for group in ("near_zero", "lower", "upper"):
            gp = [p for p in pts if p["group"] == group]
            if not gp:
                continue
            ax.scatter(
                [p["inv_f2"] for p in gp], [p["cos"] for p in gp],
                s=34 if group != "near_zero" else 30,
                marker=markers[group],
                color=colors[group],
                edgecolor="white", linewidth=0.45,
                alpha=0.92, zorder=3,
                label=labels[group],
            )
        for group in ("upper", "lower"):
            s = stats[dataset][group]
            if s["n"] >= 2:
                x0, x1 = s["x_min"], s["x_max"]
                ax.plot([x0, x1],
                        [s["a"] * x0 + s["b"], s["a"] * x1 + s["b"]],
                        color=line_colors[group], linewidth=2.2,
                        zorder=4,
                        label=f"OLS {group}")
        ax.set_xlim(*x_lim)
        ax.set_ylim(-Y_LIM, Y_LIM)
        ax.axhline(0.0, color="#777777", linewidth=0.8, zorder=1)
        ax.grid(True, color="#d0d0d0", linewidth=0.5, alpha=0.75)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_title(f"{title}: N = {len(pts)}", fontsize=13, loc="left")

        ds = stats[dataset]
        text = (
            f"upper: n={ds['upper']['n']}, "
            f"r={ds['upper']['r']:.3f}, R²={ds['upper']['R2']:.3f}\n"
            f"  y={ds['upper']['a']:.2f}·x{ds['upper']['b']:+.2f}\n"
            f"lower: n={ds['lower']['n']}, "
            f"r={ds['lower']['r']:.3f}, R²={ds['lower']['R2']:.3f}\n"
            f"  y={ds['lower']['a']:.2f}·x{ds['lower']['b']:+.2f}\n"
            f"combined r={ds['combined_r']:.3f}\n"
            f"near-zero: n={ds['near_zero']} (не в МНК)"
        )
        ax.text(
            0.985, 0.975, text,
            transform=ax.transAxes, ha="right", va="top",
            fontsize=8.4, linespacing=1.25,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.9),
            zorder=6,
        )

    axes[0].set_xlabel("1/f², с²", fontsize=11)
    axes[1].set_xlabel("1/f², с²", fontsize=11)
    fig.supylabel("cos φ", fontsize=13, x=0.012)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=colors["upper"],
               markeredgecolor="white", markersize=7, label=labels["upper"]),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=colors["lower"],
               markeredgecolor="white", markersize=7, label=labels["lower"]),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=colors["near_zero"],
               markeredgecolor="white", markersize=7, label=labels["near_zero"]),
        Line2D([0], [0], color=line_colors["upper"], linewidth=2.2,
               label="OLS upper"),
        Line2D([0], [0], color=line_colors["lower"], linewidth=2.2,
               label="OLS lower"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=5,
               fontsize=9, frameon=False, bbox_to_anchor=(0.5, 0.005))
    fig.suptitle(
        "cos φ от 1/f²: МНК отдельно для upper/lower; "
        "near-zero (|φ|≤30°, f<8.6 Гц) не входит в фит",
        fontsize=14, y=0.985,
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
        groups = {
            g: [p for p in pts if p["group"] == g]
            for g in ("upper", "lower", "near_zero")
        }
        used = [p for p in pts if p["used"]]
        assert len(used) == len(groups["upper"]) + len(groups["lower"])
        assert (len(used) + len(groups["near_zero"])) == len(pts)
        st = {}
        for g in ("upper", "lower"):
            st[g] = ols(groups[g])
        st["near_zero"] = len(groups["near_zero"])
        st["n_total"] = len(pts)
        st["n_used"] = len(used)
        st["combined_r"] = combined_r(used)
        stats[dataset] = st
        # Проверки линий и статистик.
        for g in ("upper", "lower"):
            s = stats[dataset][g]
            assert s["n"] >= 2
            assert -1.0 <= s["r"] <= 1.0
            assert abs(s["R2"] - s["r"] ** 2) < 1e-12
            x = np.array([p["inv_f2"] for p in groups[g]], float)
            assert abs(s["x_min"] - float(np.min(x))) < 1e-12
            assert abs(s["x_max"] - float(np.max(x))) < 1e-12
        # 1T ⊆ all не относится к этой задаче; проверяем суммы.

    all_x = [p["inv_f2"] for d in datasets.values() for p in d]
    pad = 0.03 * (max(all_x) - min(all_x))
    x_lim = (min(all_x) - pad, max(all_x) + pad)

    write_points_csv(CAD / "linearized_two_ols_points.csv", datasets)

    summary = {
        "source": {
            "series": "stages/movie05/cad/phase_vs_freq_linearized_series.csv",
            "impacts": "stages/movie05/cad/phase_vs_freq_linearized_impacts.csv",
        },
        "method": {
            "x": "inv_f2 = 1 / f^2",
            "y": "cos_phase = cos(phi)",
            "near_zero": "|phi| <= 30 deg (phi <= 30 or phi >= 330) and f < 8.6 Hz",
            "upper": "cos_phase >= 0",
            "lower": "cos_phase < 0",
            "ols": "numpy.polyfit(x, y, 1): y = a*x + b",
            "pearson_r": "numpy.corrcoef(x, y)[0,1]",
            "R2": "r^2",
            "line": "only within [x_min, x_max] of the group, no extrapolation",
            "combined_r": "Pearson r over all used points (upper+lower), no line",
            "approximation": "OLS only, no smoothing",
        },
        "series": stats["series"],
        "impacts": stats["impacts"],
        "checks": {
            "series_used_plus_near_zero_equals_36":
                stats["series"]["n_used"] + stats["series"]["near_zero"] == 36,
            "impacts_used_plus_near_zero_equals_119":
                stats["impacts"]["n_used"] + stats["impacts"]["near_zero"] == 119,
            "series_upper_plus_lower_equals_used":
                stats["series"]["upper"]["n"] + stats["series"]["lower"]["n"]
                == stats["series"]["n_used"],
            "impacts_upper_plus_lower_equals_used":
                stats["impacts"]["upper"]["n"] + stats["impacts"]["lower"]["n"]
                == stats["impacts"]["n_used"],
            "r_in_minus1_1": True,
            "R2_equals_r_squared": True,
            "lines_within_group_x_range": True,
        },
    }
    (CAD / "linearized_two_ols_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    plot(datasets, stats, x_lim,
         FIG / "cos_phase_vs_invf2_two_ols.svg",
         PIC / "cos_phase_vs_invf2_two_ols.png")

    for path in [CAD / "linearized_two_ols_points.csv",
                 CAD / "linearized_two_ols_summary.json",
                 FIG / "cos_phase_vs_invf2_two_ols.svg",
                 PIC / "cos_phase_vs_invf2_two_ols.png"]:
        assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
        print(f"{path.relative_to(MOVIE05 / '1D')}: {path.stat().st_size} байт")

    for dataset in ("series", "impacts"):
        s = stats[dataset]
        print(f"{dataset}: N={s['n_total']}, used={s['n_used']}, "
              f"near-zero={s['near_zero']}, upper={s['upper']['n']}, "
              f"lower={s['lower']['n']}, combined r={s['combined_r']:.6f}")
        for g in ("upper", "lower"):
            q = s[g]
            print(f"  {g}: n={q['n']} a={q['a']:.6f} b={q['b']:.6f} "
                  f"r={q['r']:.6f} R2={q['R2']:.6f} "
                  f"x={q['x_min']:.8f}..{q['x_max']:.8f}")


if __name__ == "__main__":
    main()
