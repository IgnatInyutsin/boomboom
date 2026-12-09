#!/usr/bin/env python3
"""Фильтр точек по скорости платформы в момент удара.

Критерий:
  * в каждом ударе серии v_table должен быть больше порога шума;
  * если хотя бы один удар серии не проходит — вся серия выбрасывается;
  * для точек-ударов показываются только удары из прошедших серий.

Это не фазовое окно 90…270°. Фаза остаётся исходной:
  x = 1/f², y = cos φ.
Для φ в 90…270°, если такая точка прошла по v_table, cos φ < 0;
такие точки красятся зелёным.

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
ROOT = STAGE.parents[1]
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"

RED = "#d62728"
BLUE = "#1f77b4"
GREEN = "#2ca02c"
V_EPS = 0.0  # строго v_table > 0; нулевые/отрицательные контакты отбрасываются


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


def phase_branch(phase: float) -> str:
    if not np.isfinite(phase):
        return "none"
    p = phase % 360.0
    if p <= 90.0:
        return "red"
    if p >= 270.0:
        return "blue"
    return "green"


def load_vtable() -> dict[tuple[str, str], float]:
    """(video, impact_id) -> v_table из impacts.csv."""
    out: dict[tuple[str, str], float] = {}
    for folder in sorted(
        [p for p in (ROOT / "stages" / "movie04").glob("video*") if p.is_dir()],
        key=lambda p: int(p.name[5:]) if p.name[5:].isdigit() else 0,
    ):
        path = folder / "cad" / "impacts.csv"
        if not path.exists():
            continue
        for row in read_csv(path):
            iid = str(row.get("id", "")).strip()
            if iid:
                out[(folder.name, iid)] = num(row.get("v_table", ""))
    path = ROOT / "stages" / "movie02" / "cad" / "impacts.csv"
    if path.exists():
        for row in read_csv(path):
            iid = str(row.get("id", "")).strip()
            if iid:
                out[("movie02_exp", iid)] = num(row.get("v_table", ""))
    return out


def enrich(series_rows: list[dict], impact_rows: list[dict], vmap: dict) -> tuple[list[dict], list[dict]]:
    # Сначала обогащаем удары.
    impacts = []
    for row in impact_rows:
        video = row.get("video", "")
        iid = str(row.get("impact_id", "")).strip()
        vt = vmap.get((video, iid), float("nan"))
        impacts.append(
            dict(
                **row,
                v_table=f"{vt:.6f}" if np.isfinite(vt) else "",
                v_table_sign=("+" if np.isfinite(vt) and vt > 0 else
                              "-" if np.isfinite(vt) and vt < 0 else "0"),
                passes_impact_velocity="1" if np.isfinite(vt) and vt > V_EPS else "0",
            )
        )

    by_series: dict[tuple[str, str], list[dict]] = {}
    for row in impacts:
        by_series.setdefault((row["video"], row["series_id"]), []).append(row)

    series = []
    for row in series_rows:
        key = (row["video"], row["series_id"])
        imp = by_series.get(key, [])
        vts = [num(r["v_table"]) for r in imp]
        finite = [v for v in vts if np.isfinite(v)]
        all_pass = bool(imp) and len(finite) == len(vts) and all(v > V_EPS for v in vts)
        bad = [
            f"{r['impact_id']}:{r['v_table']}"
            for r in imp if not (np.isfinite(num(r['v_table'])) and num(r['v_table']) > V_EPS)
        ]
        series.append(
            dict(
                **row,
                n_impacts_checked=len(imp),
                n_vtable_ok=sum(1 for v in vts if np.isfinite(v) and v > V_EPS),
                min_v_table=f"{min(finite):.6f}" if finite else "",
                passes_velocity_filter="1" if all_pass else "0",
                bad_impacts=";".join(bad),
            )
        )

    # Точки-удары: только из серий, прошедших фильтр.
    pass_series = {(r["video"], r["series_id"]) for r in series if r["passes_velocity_filter"] == "1"}
    impacts_out = [
        {**r, "series_passes_velocity_filter": "1" if (r["video"], r["series_id"]) in pass_series else "0"}
        for r in impacts
        if (r["video"], r["series_id"]) in pass_series
    ]
    return series, impacts_out


def scatter(ax, rows: list[dict], level: str) -> None:
    for row in rows:
        f = num(row["f_hz"])
        phase = num(row["phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase) or f <= 0:
            continue
        x = 1.0 / f ** 2
        y = float(np.cos(np.radians(phase)))
        branch = phase_branch(phase)
        color = {"red": RED, "blue": BLUE, "green": GREEN}[branch]
        marker = "s" if row["dataset"] == "movie02_exp" else "o"
        edge = "black" if row["full_verdict"] == "FAIL" else color
        lw = 1.4 if row["full_verdict"] == "FAIL" else 0.9
        if level == "series":
            ax.scatter([x], [y], s=78, marker=marker, facecolor=color,
                       edgecolor=edge, linewidth=lw, zorder=5, alpha=0.95)
        else:
            ax.scatter([x], [y], s=18, marker=marker, facecolor=color,
                       edgecolor=edge if row["full_verdict"] == "FAIL" else "none",
                       linewidth=0.5, alpha=0.75, zorder=4)


def add_labels(ax, rows: list[dict]) -> None:
    seen: set[str] = set()
    for row in rows:
        key = row["video"]
        if key in seen:
            continue
        seen.add(key)
        f = num(row["f_hz"])
        phase = num(row["phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase) or f <= 0:
            continue
        x = 1.0 / f ** 2
        y = float(np.cos(np.radians(phase)))
        label = "02e" if row["dataset"] == "movie02_exp" else f"v{row['video_num']}"
        ax.annotate(label, (x, y), xytext=(4, 4), textcoords="offset points",
                    fontsize=7, color="#333333", zorder=8)


def style_axes(ax) -> None:
    ax.set_xlim(0.006, 0.028)
    ax.set_ylim(-0.35, 1.06)
    ax.set_xticks([0.006, 0.008, 0.010, 0.012, 0.014, 0.016, 0.018,
                   0.020, 0.022, 0.024, 0.026, 0.028])
    ax.set_yticks(np.arange(-0.2, 1.01, 0.2))
    ax.grid(True, color="#c9c9c9", linewidth=0.6, alpha=0.75)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("1 / f², с²")
    ax.set_ylabel("cos φ")


def add_secondary_axes(ax) -> None:
    secx = ax.secondary_xaxis(
        "top",
        functions=(lambda x: 1.0 / np.sqrt(np.maximum(x, 1e-12)),
                   lambda f: 1.0 / np.maximum(f, 1e-12) ** 2),
    )
    secx.set_xticks([6, 7, 8, 9, 10, 11])
    secx.set_xlabel("f, Гц")

    secy = ax.secondary_yaxis(
        "right",
        functions=(lambda y: np.degrees(np.arccos(np.clip(y, -1.0, 1.0))),
                   lambda p: np.cos(np.radians(p))),
    )
    secy.set_yticks([0, 30, 60, 90, 120, 150, 180])
    secy.set_ylabel("arccos(cos φ), °")


def make_plot(rows: list[dict], level: str, out_svg: Path, out_png: Path | None) -> None:
    fig, ax = plt.subplots(figsize=(11.8, 7.0))
    scatter(ax, rows, level)
    if level == "series":
        add_labels(ax, rows)
    style_axes(ax)
    add_secondary_axes(ax)
    title = ("Серии после фильтра v_table > 0: cos φ от 1/f²"
             if level == "series" else
             "Удары из прошедших серий (v_table > 0): cos φ от 1/f²")
    ax.set_title(title, fontsize=12, loc="left", pad=40)
    handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=RED,
               markeredgecolor=RED, linestyle="None", markersize=7),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=BLUE,
               markeredgecolor=BLUE, linestyle="None", markersize=7),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=GREEN,
               markeredgecolor=GREEN, linestyle="None", markersize=7),
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#777777",
               markeredgecolor="#777777", linestyle="None", markersize=7),
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white",
               markeredgecolor="black", linestyle="None", markersize=7,
               markeredgewidth=1.4),
    ]
    labels = ["0…90°", "270…360°", "90…270° (прошла фильтр)", "movie02_exp",
              "полный FAIL (обводка)"]
    ax.legend(handles, labels, loc="lower right", fontsize=6.8,
              frameon=True, framealpha=0.92, ncol=2)
    fig.text(
        0.012, 0.012,
        "Фильтр: v_table > 0 в каждом ударе; серия — только если все удары прошли. "
        "x = 1/f², y = cos φ; без g, A, e и без аппроксимации.",
        fontsize=7.4, color="#444444",
    )
    fig.subplots_adjust(left=0.075, right=0.91, top=0.82, bottom=0.13)
    fig.savefig(out_svg)
    if out_png is not None:
        fig.savefig(out_png, dpi=170)
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    series = read_csv(CAD / "phase_vs_freq_series.csv")
    impacts = read_csv(CAD / "phase_vs_freq_impacts.csv")
    vmap = load_vtable()
    series_enriched, impacts_enriched = enrich(series, impacts, vmap)

    series_fields = list(series[0].keys()) + [
        "n_impacts_checked", "n_vtable_ok", "min_v_table",
        "passes_velocity_filter", "bad_impacts",
    ]
    impact_fields = list(impacts[0].keys()) + [
        "v_table", "v_table_sign", "passes_impact_velocity",
        "series_passes_velocity_filter",
    ]
    write_csv(CAD / "phase_vs_freq_velocity_series.csv", series_enriched, series_fields)
    write_csv(CAD / "phase_vs_freq_velocity_impacts.csv", impacts_enriched, impact_fields)

    kept_series = [r for r in series_enriched if r["passes_velocity_filter"] == "1"]
    dropped = [r for r in series_enriched if r["passes_velocity_filter"] != "1"]
    counts = {
        "threshold_v_table": V_EPS,
        "series_total": len(series_enriched),
        "series_kept": len(kept_series),
        "series_dropped": len(dropped),
        "impacts_total": len(impacts),
        "impacts_kept": len(impacts_enriched),
        "impacts_dropped": len(impacts) - len(impacts_enriched),
        "kept_by_branch": {
            "red": sum(phase_branch(num(r["phase_deg"])) == "red" for r in kept_series),
            "blue": sum(phase_branch(num(r["phase_deg"])) == "blue" for r in kept_series),
            "green": sum(phase_branch(num(r["phase_deg"])) == "green" for r in kept_series),
        },
        "dropped_series": [
            {
                "video": r["video"],
                "series_id": r["series_id"],
                "phase_deg": r["phase_deg"],
                "f_hz": r["f_hz"],
                "min_v_table": r["min_v_table"],
                "bad_impacts": r["bad_impacts"],
                "full_verdict": r["full_verdict"],
            }
            for r in dropped
        ],
    }
    (CAD / "velocity_filter_summary.json").write_text(
        json.dumps(counts, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    make_plot(kept_series, "series", FIG / "phase_vs_freq_velocity_filtered.svg",
              PIC / "phase_vs_freq_velocity_filtered.png")
    make_plot(impacts_enriched, "impacts", FIG / "phase_vs_freq_velocity_filtered_impacts.svg", None)

    print(f"серии: {len(series_enriched)} -> {len(kept_series)}; "
          f"исключено {len(dropped)}")
    print(f"удары: {len(impacts)} -> {len(impacts_enriched)}")
    print(f"по ветвям: {counts['kept_by_branch']}")
    print("исключённые серии:")
    for r in dropped:
        print(f"  {r['video']} S{r['series_id']}: phase={float(r['phase_deg']):.1f}°, "
              f"min v_table={r['min_v_table']}, bad={r['bad_impacts']}")


if __name__ == "__main__":
    main()
