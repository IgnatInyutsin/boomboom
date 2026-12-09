#!/usr/bin/env python3
"""Свёрнутая фаза 1T-удара от частоты стола.

Правило:
  * 0…90°       — красная точка, фаза как есть;
  * 270…360°    — синяя точка, фаза = 360 - phi;
  * 90…270°     — не наносится.

Источник — уже собранные таблицы movie05:
  cad/phase_vs_freq_series.csv
  cad/phase_vs_freq_impacts.csv

Пишет только в stages/movie05.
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

RED = "#d62728"
BLUE = "#1f77b4"
EPS = 1e-9


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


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


def fold(phase: float) -> tuple[float, str]:
    """Вернуть (свёрнутая фаза, branch) или (nan, 'omitted')."""
    if not np.isfinite(phase):
        return float("nan"), "omitted"
    raw = float(phase)
    if 270.0 - EPS <= raw <= 360.0 + EPS and raw > EPS:
        folded = 360.0 - raw
        if abs(folded) < 1e-12:
            folded = 0.0
        return float(folded), "blue"
    p = raw % 360.0
    if -EPS <= p <= 90.0 + EPS:
        return float(p), "red"
    return float("nan"), "omitted"


def enrich(rows: list[dict], fields: list[str]) -> list[dict]:
    out = []
    for row in rows:
        phase = num(row.get("phase_deg", ""))
        folded, branch = fold(phase)
        item = {field: row.get(field, "") for field in fields}
        item["phase_original_deg"] = f"{phase:.6f}" if np.isfinite(phase) else ""
        item["folded_phase_deg"] = f"{folded:.6f}" if np.isfinite(folded) else ""
        item["branch"] = branch
        item["plotted"] = "1" if branch != "omitted" else "0"
        out.append(item)
    return out


def style_axes(ax, show_xlabel: bool) -> None:
    ax.set_xlim(6.05, 11.05)
    ax.set_ylim(-4, 94)
    ax.set_yticks(np.arange(0, 91, 15))
    ax.set_xticks(np.arange(6, 12, 1))
    ax.grid(True, which="major", color="#c9c9c9", linewidth=0.6, alpha=0.75)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylabel("свёрнутая фаза, °")
    if show_xlabel:
        ax.set_xlabel("частота стола f = 16 / T, Гц")


def point_style(row: dict) -> tuple[str, str, str, float]:
    color = RED if row["branch"] == "red" else BLUE
    marker = "s" if row["dataset"] == "movie02_exp" else "o"
    edge = "black" if row["full_verdict"] == "FAIL" else color
    lw = 1.4 if row["full_verdict"] == "FAIL" else 0.9
    return color, marker, edge, lw


def scatter_series(ax, rows: list[dict]) -> None:
    for row in rows:
        if row["branch"] == "omitted":
            continue
        f = num(row["f_hz"])
        phase = num(row["folded_phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase):
            continue
        color, marker, edge, lw = point_style(row)
        ax.scatter(
            [f], [phase], s=76, marker=marker, facecolor=color,
            edgecolor=edge, linewidth=lw, zorder=5, alpha=0.95,
        )


def scatter_impacts(ax, rows: list[dict]) -> None:
    for row in rows:
        if row["branch"] == "omitted":
            continue
        f = num(row["f_hz"])
        phase = num(row["folded_phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase):
            continue
        color, marker, edge, lw = point_style(row)
        ax.scatter(
            [f], [phase], s=17, marker=marker, facecolor=color,
            edgecolor=edge if row["full_verdict"] == "FAIL" else "none",
            linewidth=0.5, alpha=0.72, zorder=4,
        )


def add_series_labels(ax, rows: list[dict]) -> None:
    seen: set[str] = set()
    for row in rows:
        if row["branch"] == "omitted":
            continue
        key = row["video"]
        if key in seen:
            continue
        seen.add(key)
        f = num(row["f_hz"])
        phase = num(row["folded_phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase):
            continue
        label = "02e" if row["dataset"] == "movie02_exp" else f"v{row['video_num']}"
        dx, dy = 4, 4
        if row["dataset"] == "movie02_exp":
            dx, dy = 4, -10
        ax.annotate(
            label, (f, phase), xytext=(dx, dy), textcoords="offset points",
            fontsize=7, color="#333333", zorder=8,
        )


def legend_handles() -> tuple[list, list[str]]:
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=RED,
               markeredgecolor=RED, linestyle="None", markersize=7),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=BLUE,
               markeredgecolor=BLUE, linestyle="None", markersize=7),
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#777777",
               markeredgecolor="#777777", linestyle="None", markersize=7),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white",
               markeredgecolor="black", linestyle="None", markersize=7,
               markeredgewidth=1.4),
    ]
    labels = [
        "0…90° (как есть)",
        "270…360° → 360−φ",
        "movie02_exp",
        "полный FAIL (обводка)",
    ]
    return handles, labels


def counts(series_rows: list[dict], impact_rows: list[dict]) -> dict:
    def branch_counts(rows):
        return {
            "red": sum(r["branch"] == "red" for r in rows),
            "blue": sum(r["branch"] == "blue" for r in rows),
            "omitted": sum(r["branch"] == "omitted" for r in rows),
            "total": len(rows),
        }
    return {
        "series": branch_counts(series_rows),
        "impacts": branch_counts(impact_rows),
    }


def make_figure(series_rows, impact_rows, combined: bool):
    if combined:
        fig, axes = plt.subplots(
            2, 1, figsize=(12.8, 8.8), sharex=True,
            gridspec_kw={"height_ratios": [1.08, 0.92]},
        )
        ax1, ax2 = axes
    else:
        fig, ax1 = plt.subplots(figsize=(11.6, 6.1))
        ax2 = None

    scatter_series(ax1, series_rows)
    add_series_labels(ax1, series_rows)
    style_axes(ax1, show_xlabel=not combined)
    ax1.set_title(
        "Средняя свёрнутая фаза 1T-серии: 0…90° и 270…360° → 360−φ",
        fontsize=11, loc="left", pad=6,
    )
    handles, labels = legend_handles()
    if combined:
        ax1.legend(handles, labels, loc="upper left", fontsize=6.8,
                   frameon=True, framealpha=0.9, ncol=2)
    else:
        ax1.legend(handles, labels, loc="upper left", bbox_to_anchor=(0.01, 0.99),
                   fontsize=7.2, frameon=True, framealpha=0.9, ncol=2)

    if combined:
        scatter_impacts(ax2, impact_rows)
        style_axes(ax2, show_xlabel=True)
        ax2.set_title(
            "Свёрнутая фаза отдельных ударов: 90…270° не нанесены",
            fontsize=11, loc="left", pad=6,
        )
        c = counts(series_rows, impact_rows)
        ax1.text(
            0.985, 0.965,
            f"серии: {c['series']['red']} красных + {c['series']['blue']} синих\n"
            f"исключено серий 90…270°: {c['series']['omitted']}\n"
            f"удары: {c['impacts']['red']} красных + {c['impacts']['blue']} синих\n"
            f"исключено ударов: {c['impacts']['omitted']}",
            transform=ax1.transAxes, ha="right", va="top", fontsize=7.4,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#cccccc", alpha=0.9),
        )
        fig.suptitle(
            "Свёрнутая фаза 1T-удара от частоты стола (k = 16)",
            fontsize=14, y=0.975,
        )
        fig.text(
            0.012, 0.012,
            "Красный: φ = phase. Синий: φ = 360° − phase. "
            "Точки с phase 90…270° не нанесены; без аппроксимации.",
            fontsize=7.8, color="#444444",
        )
        fig.subplots_adjust(left=0.075, right=0.985, top=0.925, bottom=0.12, hspace=0.16)
        fig.savefig(FIG / "phase_vs_freq_folded.svg")
        fig.savefig(PIC / "phase_vs_freq_folded.png", dpi=170)
    else:
        fig.text(
            0.01, 0.01,
            "Красный: φ = phase. Синий: φ = 360° − phase. "
            "Точки с phase 90…270° не нанесены; без аппроксимации.",
            fontsize=7.6, color="#444444",
        )
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        fig.savefig(FIG / "phase_vs_freq_folded_series.svg")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    series = read_csv(CAD / "phase_vs_freq_series.csv")
    impacts = read_csv(CAD / "phase_vs_freq_impacts.csv")

    series_fields = [
        "dataset", "source", "video", "video_num", "series_id", "impact_from",
        "impact_to", "n_impacts", "t0_video_s", "t1_video_s", "period_video_s",
        "period_real_s", "f_hz", "f_nominal_hz", "phase_deg", "phase_max_dev_deg",
        "phase_std_deg", "ratio_mean", "ratio_std", "full_verdict", "diagnostic",
        "quality_note", "series_min_impacts", "impact_list",
    ]
    impact_fields = [
        "dataset", "source", "video", "video_num", "series_id", "impact_id",
        "order", "t_video_s", "t_real_s", "f_hz", "phase_deg",
        "phase_dev_from_mean_deg", "f_inst_real_hz", "full_verdict",
        "diagnostic", "quality_note",
    ]

    series_folded = enrich(series, series_fields)
    impacts_folded = enrich(impacts, impact_fields)
    out_series_fields = series_fields + ["phase_original_deg", "folded_phase_deg", "branch", "plotted"]
    out_impacts_fields = impact_fields + ["phase_original_deg", "folded_phase_deg", "branch", "plotted"]

    write_csv(CAD / "phase_vs_freq_folded_series.csv", series_folded, out_series_fields)
    write_csv(CAD / "phase_vs_freq_folded_impacts.csv", impacts_folded, out_impacts_fields)

    c = counts(series_folded, impacts_folded)
    excluded_series = [
        {
            "video": r["video"],
            "series_id": r["series_id"],
            "phase_deg": r["phase_original_deg"],
            "f_hz": r["f_hz"],
            "full_verdict": r["full_verdict"],
        }
        for r in series_folded if r["branch"] == "omitted"
    ]
    summary = {
        "mapping": {
            "red": "0 <= phase <= 90: folded = phase",
            "blue": "270 <= phase <= 360: folded = 360 - phase",
            "omitted": "90 < phase < 270: not plotted",
        },
        "counts": c,
        "excluded_series": excluded_series,
    }
    (CAD / "folded_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    make_figure(series_folded, impacts_folded, combined=True)
    make_figure(series_folded, impacts_folded, combined=False)

    print(
        f"серии: {c['series']['red']} красных + {c['series']['blue']} синих, "
        f"исключено {c['series']['omitted']}"
    )
    print(
        f"удары: {c['impacts']['red']} красных + {c['impacts']['blue']} синих, "
        f"исключено {c['impacts']['omitted']}"
    )
    print("исключённые серии 90…270°:")
    for item in excluded_series:
        print(
            f"  {item['video']} S{item['series_id']}: "
            f"{float(item['phase_deg']):.1f}° при {float(item['f_hz']):.2f} Гц"
        )


if __name__ == "__main__":
    main()
