#!/usr/bin/env python3
"""Линеаризованный график: cos(исходная фаза) от 1/f².

Только координатная замена:
    x = 1 / f²
    y = cos φ

Берутся ВСЕ точки исходных файлов:
    phase_vs_freq_series.csv  — 36 серий,
    phase_vs_freq_impacts.csv — 119 ударов.

Нет фильтра по plotted, нет деления на branch, точки 90…270° не
выбрасываются. cos φ автоматически склеивает φ и 360−φ, поэтому
зеркальные фазы дают одну и ту же точку на графике.

Никаких g, A, e, теоретических линий и подгонки нет.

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

MOVIE04 = "#2b6cb0"
MOVIE02 = "#dd6b20"


def read_csv(path: Path) -> tuple[list[dict], list[str]]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        fields = list(reader.fieldnames or [])
    return rows, fields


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


def transform(row: dict) -> dict:
    f = num(row.get("f_hz", ""))
    phase = num(row.get("phase_deg", ""))
    if not np.isfinite(f) or not np.isfinite(phase) or f <= 0:
        return dict(inv_f2="", cos_phase="")
    inv_f2 = 1.0 / (f * f)
    # cos(φ) = cos(360° − φ): зеркальные фазы дают одну точку.
    cos_phase = float(np.cos(np.radians(phase)))
    return dict(inv_f2=f"{inv_f2:.8f}", cos_phase=f"{cos_phase:.8f}")


def enrich(rows: list[dict], fields: list[str]) -> list[dict]:
    out = []
    for row in rows:
        item = {field: row.get(field, "") for field in fields}
        item.update(transform(row))
        out.append(item)
    return out


def style_axes(ax) -> None:
    ax.set_xlim(0.006, 0.028)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xticks([0.006, 0.008, 0.010, 0.012, 0.014, 0.016, 0.018,
                   0.020, 0.022, 0.024, 0.026, 0.028])
    ax.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.axhline(0.0, color="#9a9a9a", linewidth=0.8, zorder=1)
    ax.grid(True, color="#c9c9c9", linewidth=0.6, alpha=0.75)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("1 / f², с²")
    ax.set_ylabel("cos φ")


def add_secondary_axes(ax) -> None:
    # Сверху — обычная частота f, Гц.
    secx = ax.secondary_xaxis(
        "top",
        functions=(lambda x: 1.0 / np.sqrt(np.maximum(x, 1e-12)),
                   lambda f: 1.0 / np.maximum(f, 1e-12) ** 2),
    )
    secx.set_xticks([6, 7, 8, 9, 10, 11])
    secx.set_xlabel("f, Гц")

    # Справа — cos-эквивалент фазы: arccos(y) в 0…180°.
    secy = ax.secondary_yaxis(
        "right",
        functions=(lambda y: np.degrees(np.arccos(np.clip(y, -1.0, 1.0))),
                   lambda p: np.cos(np.radians(p))),
    )
    secy.set_yticks([0, 30, 60, 90, 120, 150, 180])
    secy.set_ylabel("φ (cos-эквивалент), °")


def point_style(row: dict) -> tuple[str, str]:
    is_exp = row.get("dataset") == "movie02_exp"
    color = MOVIE02 if is_exp else MOVIE04
    marker = "s" if is_exp else "o"
    return color, marker


def scatter_rows(ax, rows: list[dict], level: str) -> None:
    for row in rows:
        x = num(row["inv_f2"])
        y = num(row["cos_phase"])
        if not np.isfinite(x) or not np.isfinite(y):
            continue
        color, marker = point_style(row)
        fail = row.get("full_verdict") == "FAIL"
        edge = "black" if fail else color
        if level == "series":
            ax.scatter([x], [y], s=76, marker=marker, facecolor=color,
                       edgecolor=edge, linewidth=1.4 if fail else 0.9,
                       zorder=5, alpha=0.95)
        else:
            ax.scatter([x], [y], s=17, marker=marker, facecolor=color,
                       edgecolor="black" if fail else "none",
                       linewidth=0.6, alpha=0.72, zorder=4)


def add_series_labels(ax, rows: list[dict]) -> None:
    seen: set[str] = set()
    for row in rows:
        key = row.get("video", "")
        if key in seen:
            continue
        seen.add(key)
        x = num(row["inv_f2"])
        y = num(row["cos_phase"])
        if not np.isfinite(x) or not np.isfinite(y):
            continue
        label = "02e" if row.get("dataset") == "movie02_exp" else f"v{row.get('video_num', '?')}"
        dx, dy = 4, 4
        if row.get("dataset") == "movie02_exp":
            dx, dy = 4, -10
        ax.annotate(label, (x, y), xytext=(dx, dy), textcoords="offset points",
                    fontsize=7, color="#333333", zorder=8)


def legend_handles() -> tuple[list, list[str]]:
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=MOVIE04,
               markeredgecolor=MOVIE04, linestyle="None", markersize=7),
        Line2D([0], [0], marker="s", color="none", markerfacecolor=MOVIE02,
               markeredgecolor=MOVIE02, linestyle="None", markersize=7),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white",
               markeredgecolor="black", linestyle="None", markersize=7,
               markeredgewidth=1.4),
    ]
    labels = [
        "movie04",
        "movie02_exp",
        "FAIL (обводка)",
    ]
    return handles, labels


def make_plot(rows: list[dict], level: str, out_svg: Path,
              out_png: Path | None, total_text: str) -> None:
    fig, ax = plt.subplots(figsize=(11.8, 7.0))
    scatter_rows(ax, rows, level)
    if level == "series":
        add_series_labels(ax, rows)
    style_axes(ax)
    add_secondary_axes(ax)
    if level == "series":
        title = "Линеаризованная фаза 1T-серии: cos φ от 1/f² — все точки"
    else:
        title = "Линеаризованная фаза отдельных ударов: cos φ от 1/f² — все точки"
    ax.set_title(title, fontsize=12, loc="left", pad=40)
    handles, labels = legend_handles()
    ax.legend(handles, labels, loc="lower right", fontsize=7.0,
              frameon=True, framealpha=0.92, ncol=1)
    fig.text(
        0.012, 0.022,
        f"{total_text}; φ и 360−φ дают один cos φ; аппроксимации нет.",
        fontsize=7.8, color="#444444",
    )
    fig.text(
        0.012, 0.008,
        "x = 1/f², y = cos φ; без g, A и e; фильтра по фазе нет.",
        fontsize=7.8, color="#444444",
    )
    fig.subplots_adjust(left=0.075, right=0.91, top=0.82, bottom=0.14)
    fig.savefig(out_svg)
    if out_png is not None:
        fig.savefig(out_png, dpi=170)
    plt.close(fig)


def counts(rows: list[dict]) -> dict:
    movie04 = sum(r.get("dataset") == "movie04" for r in rows)
    movie02 = sum(r.get("dataset") == "movie02_exp" for r in rows)
    fail = sum(r.get("full_verdict") == "FAIL" for r in rows)
    negative = sum(num(r["cos_phase"]) < 0 for r in rows)
    return {
        "movie04": movie04,
        "movie02_exp": movie02,
        "fail": fail,
        "negative_cos": negative,
    }


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    series, series_fields = read_csv(CAD / "phase_vs_freq_series.csv")
    impacts, impact_fields = read_csv(CAD / "phase_vs_freq_impacts.csv")

    series_lin = enrich(series, series_fields)
    impacts_lin = enrich(impacts, impact_fields)
    out_series_fields = series_fields + ["inv_f2", "cos_phase"]
    out_impact_fields = impact_fields + ["inv_f2", "cos_phase"]

    write_csv(CAD / "phase_vs_freq_linearized_series.csv", series_lin, out_series_fields)
    write_csv(CAD / "phase_vs_freq_linearized_impacts.csv", impacts_lin, out_impact_fields)

    series_counts = counts(series_lin)
    impact_counts = counts(impacts_lin)
    series_cos = np.array([num(r["cos_phase"]) for r in series_lin], dtype=float)
    impact_cos = np.array([num(r["cos_phase"]) for r in impacts_lin], dtype=float)

    summary = {
        "mapping": {"x": "1 / f^2", "y": "cos(phase_deg)"},
        "phase_range_deg": [0, 360],
        "filters": {
            "plotted": False,
            "branch": False,
            "drop_90_270": False,
        },
        "uses_g": False,
        "uses_A": False,
        "uses_e": False,
        "counts": {
            "series": len(series_lin),
            "impacts": len(impacts_lin),
            "series_by_dataset": {
                "movie04": series_counts["movie04"],
                "movie02_exp": series_counts["movie02_exp"],
            },
            "impacts_by_dataset": {
                "movie04": impact_counts["movie04"],
                "movie02_exp": impact_counts["movie02_exp"],
            },
            "series_fail": series_counts["fail"],
            "impacts_fail": impact_counts["fail"],
            "series_negative_cos": series_counts["negative_cos"],
            "impacts_negative_cos": impact_counts["negative_cos"],
        },
        "cos_range": {
            "series": [float(np.nanmin(series_cos)), float(np.nanmax(series_cos))],
            "impacts": [float(np.nanmin(impact_cos)), float(np.nanmax(impact_cos))],
        },
        "note": (
            "Использованы все точки, без фильтра plotted и без деления на branch. "
            "y = cos(phase_deg) при исходной фазе 0…360: φ и 360−φ дают один "
            "и тот же cos φ, поэтому зеркальные фазы сливаются. "
            "Отрицательный cos — нормальное движение платформы вниз. "
            "Аппроксимации нет."
        ),
    }
    (CAD / "linearized_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    make_plot(
        series_lin, "series",
        FIG / "phase_vs_freq_linearized.svg",
        PIC / "phase_vs_freq_linearized.png",
        f"Все {len(series_lin)} серий (movie04: {series_counts['movie04']}, "
        f"movie02_exp: {series_counts['movie02_exp']})",
    )
    make_plot(
        impacts_lin, "impacts",
        FIG / "phase_vs_freq_linearized_impacts.svg", None,
        f"Все {len(impacts_lin)} ударов (movie04: {impact_counts['movie04']}, "
        f"movie02_exp: {impact_counts['movie02_exp']})",
    )

    print(f"серии: всего {len(series_lin)} "
          f"(movie04 {series_counts['movie04']} + movie02_exp {series_counts['movie02_exp']}); "
          f"cos<0: {series_counts['negative_cos']}; "
          f"cos ∈ [{np.nanmin(series_cos):.4f}, {np.nanmax(series_cos):.4f}]")
    print(f"удары: всего {len(impacts_lin)} "
          f"(movie04 {impact_counts['movie04']} + movie02_exp {impact_counts['movie02_exp']}); "
          f"cos<0: {impact_counts['negative_cos']}; "
          f"cos ∈ [{np.nanmin(impact_cos):.4f}, {np.nanmax(impact_cos):.4f}]")
    print("x=1/f², y=cos φ (φ 0…360); все точки, без фильтра и аппроксимации")


if __name__ == "__main__":
    main()
