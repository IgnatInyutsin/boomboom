#!/usr/bin/env python3
"""Линеаризованный график: cos(свёрнутая фаза) от 1/f².

Только координатная замена:
    x = 1 / f²
    y = cos φ

Никаких g, A, e, теоретических линий и подгонки нет.
Данные — только точки из свёрнутого графика, прошедшие правило
0…90° / 270…360° → 0…90°; точки 90…270° не используются.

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


def transform(row: dict) -> dict:
    f = num(row.get("f_hz", ""))
    phase = num(row.get("folded_phase_deg", ""))
    if not np.isfinite(f) or not np.isfinite(phase) or f <= 0:
        return dict(inv_f2="", cos_phase="")
    inv_f2 = 1.0 / (f * f)
    cos_phase = float(np.cos(np.radians(phase)))
    return dict(inv_f2=f"{inv_f2:.8f}", cos_phase=f"{cos_phase:.8f}")


def enrich(rows: list[dict], fields: list[str]) -> list[dict]:
    out = []
    for row in rows:
        if row.get("plotted", "0") != "1":
            continue
        item = {field: row.get(field, "") for field in fields}
        item.update(transform(row))
        out.append(item)
    return out


def style_axes(ax) -> None:
    ax.set_xlim(0.006, 0.028)
    ax.set_ylim(-0.02, 1.04)
    ax.set_xticks([0.006, 0.008, 0.010, 0.012, 0.014, 0.016, 0.018,
                   0.020, 0.022, 0.024, 0.026, 0.028])
    ax.set_yticks(np.arange(0, 1.01, 0.2))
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

    # Справа — фаза φ, °.
    secy = ax.secondary_yaxis(
        "right",
        functions=(lambda y: np.degrees(np.arccos(np.clip(y, -1.0, 1.0))),
                   lambda p: np.cos(np.radians(p))),
    )
    secy.set_yticks([0, 15, 30, 45, 60, 75, 90])
    secy.set_ylabel("φ, °")


def point_style(row: dict) -> tuple[str, str, str, float]:
    color = RED if row["branch"] == "red" else BLUE
    marker = "s" if row["dataset"] == "movie02_exp" else "o"
    edge = "black" if row["full_verdict"] == "FAIL" else color
    lw = 1.4 if row["full_verdict"] == "FAIL" else 0.9
    return color, marker, edge, lw


def scatter_rows(ax, rows: list[dict], level: str) -> None:
    for row in rows:
        x = num(row["inv_f2"])
        y = num(row["cos_phase"])
        if not np.isfinite(x) or not np.isfinite(y):
            continue
        color, marker, edge, lw = point_style(row)
        if level == "series":
            ax.scatter([x], [y], s=76, marker=marker, facecolor=color,
                       edgecolor=edge, linewidth=lw, zorder=5, alpha=0.95)
        else:
            ax.scatter([x], [y], s=17, marker=marker, facecolor=color,
                       edgecolor=edge if row["full_verdict"] == "FAIL" else "none",
                       linewidth=0.5, alpha=0.72, zorder=4)


def add_series_labels(ax, rows: list[dict]) -> None:
    seen: set[str] = set()
    for row in rows:
        key = row["video"]
        if key in seen:
            continue
        seen.add(key)
        x = num(row["inv_f2"])
        y = num(row["cos_phase"])
        if not np.isfinite(x) or not np.isfinite(y):
            continue
        label = "02e" if row["dataset"] == "movie02_exp" else f"v{row['video_num']}"
        dx, dy = 4, 4
        if row["dataset"] == "movie02_exp":
            dx, dy = 4, -10
        ax.annotate(label, (x, y), xytext=(dx, dy), textcoords="offset points",
                    fontsize=7, color="#333333", zorder=8)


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


def make_plot(rows: list[dict], level: str, out_svg: Path, out_png: Path | None) -> None:
    fig, ax = plt.subplots(figsize=(11.8, 7.0))
    scatter_rows(ax, rows, level)
    if level == "series":
        add_series_labels(ax, rows)
    style_axes(ax)
    add_secondary_axes(ax)
    if level == "series":
        ax.set_title("Линеаризованная фаза 1T-серии: cos φ от 1/f²",
                     fontsize=12, loc="left", pad=40)
    else:
        ax.set_title("Линеаризованная фаза отдельных ударов: cos φ от 1/f²",
                     fontsize=12, loc="left", pad=40)
    handles, labels = legend_handles()
    ax.legend(handles, labels, loc="lower right", fontsize=7.0,
              frameon=True, framealpha=0.92, ncol=2)
    fig.text(
        0.012, 0.012,
        "x = 1/f², y = cos φ; без g, A, e и без аппроксимации.",
        fontsize=7.8, color="#444444",
    )
    fig.subplots_adjust(left=0.075, right=0.91, top=0.82, bottom=0.13)
    fig.savefig(out_svg)
    if out_png is not None:
        fig.savefig(out_png, dpi=170)
    plt.close(fig)


def counts(rows: list[dict]) -> str:
    red = sum(r["branch"] == "red" for r in rows)
    blue = sum(r["branch"] == "blue" for r in rows)
    return f"{red} красных + {blue} синих"


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    series = read_csv(CAD / "phase_vs_freq_folded_series.csv")
    impacts = read_csv(CAD / "phase_vs_freq_folded_impacts.csv")

    series_fields = [
        "dataset", "source", "video", "video_num", "series_id", "impact_from",
        "impact_to", "n_impacts", "t0_video_s", "t1_video_s", "period_video_s",
        "period_real_s", "f_hz", "f_nominal_hz", "phase_deg", "phase_max_dev_deg",
        "phase_std_deg", "ratio_mean", "ratio_std", "full_verdict", "diagnostic",
        "quality_note", "series_min_impacts", "impact_list", "phase_original_deg",
        "folded_phase_deg", "branch", "plotted",
    ]
    impact_fields = [
        "dataset", "source", "video", "video_num", "series_id", "impact_id",
        "order", "t_video_s", "t_real_s", "f_hz", "phase_deg",
        "phase_dev_from_mean_deg", "f_inst_real_hz", "full_verdict",
        "diagnostic", "quality_note", "phase_original_deg", "folded_phase_deg",
        "branch", "plotted",
    ]

    series_lin = enrich(series, series_fields)
    impacts_lin = enrich(impacts, impact_fields)
    out_series_fields = series_fields + ["inv_f2", "cos_phase"]
    out_impact_fields = impact_fields + ["inv_f2", "cos_phase"]

    write_csv(CAD / "phase_vs_freq_linearized_series.csv", series_lin, out_series_fields)
    write_csv(CAD / "phase_vs_freq_linearized_impacts.csv", impacts_lin, out_impact_fields)

    summary = {
        "mapping": {"x": "1 / f^2", "y": "cos(phi_folded)"},
        "uses_g": False,
        "uses_A": False,
        "uses_e": False,
        "counts": {
            "series": len(series_lin),
            "impacts": len(impacts_lin),
            "series_text": counts(series_lin),
            "impacts_text": counts(impacts_lin),
        },
        "note": "Только замена координат; без аппроксимации.",
    }
    (CAD / "linearized_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    make_plot(series_lin, "series", FIG / "phase_vs_freq_linearized.svg",
              PIC / "phase_vs_freq_linearized.png")
    make_plot(impacts_lin, "impacts", FIG / "phase_vs_freq_linearized_impacts.svg", None)

    print(f"серии: {counts(series_lin)} (всего {len(series_lin)})")
    print(f"удары: {counts(impacts_lin)} (всего {len(impacts_lin)})")
    print("x=1/f², y=cos φ; g, A, e не используются")


if __name__ == "__main__":
    main()
