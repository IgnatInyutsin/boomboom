#!/usr/bin/env python3
"""Фаза удара в 1T-серии от частоты стола.

Источники (только чтение):
  * stages/movie04/video*/cad/series.csv + series_impacts.csv + params.csv
  * stages/movie02_exp/cad/series.csv + series_impacts.csv
  * stages/movie03/cad/... — только проверка, что 1T-серий нет

Пишет только в stages/movie05:
  * cad/phase_vs_freq_series.csv   — точки уровня серии;
  * cad/phase_vs_freq_impacts.csv  — точки уровня удара;
  * cad/phase_vs_freq.csv          — длинная таблица оба уровня;
  * cad/summary.json               — счётчики, диапазоны, проверки;
  * cad/movie03_check.json         — почему movie03 не включён;
  * fig/phase_vs_freq.svg          — две панели (серии + удары);
  * fig/phase_vs_freq_series.svg   — только серии;
  * fig/phase_vs_freq_impacts.svg  — только удары;
  * pic/phase_vs_freq.png          — растровое превью.
"""
from __future__ import annotations

import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
STAGE = Path(__file__).resolve().parents[1]
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"

M04 = ROOT / "stages" / "movie04"
M02E = ROOT / "stages" / "movie02_exp"
M03 = ROOT / "stages" / "movie03"

DATASET_M04 = "movie04"
DATASET_EXP = "movie02_exp"

# Качественные пометки по итогам этапов; полный verdict берётся из params.csv.
QUALITY_NOTE = {
    1: "WARN check_adequacy; серии 1T приняты",
    2: "полный FAIL из-за подготовки 0…40 с; серии 1T из рабочей части",
    3: "WARN; серии 1T приняты",
    4: "WARN (сырая e>0.9); серии 1T приняты",
    5: "WARN (низкоэнергетический старт); серия 1T принята",
    6: "диагностика: свободного полёта нет, серия формальная",
    7: "полный FAIL по длительному касанию; трек/физика/серии OK",
    8: "полный FAIL по касанию в конце 472…479 с; трек/физика/серии OK",
    9: "WARN; серии 1T приняты",
    10: "OK; серии 1T приняты",
    11: "WARN (покрытие 0.776); серии 1T приняты",
    12: "WARN; серий 1T нет",
    13: "WARN (сырая e>0.941); серия 1T принята",
}


def read_csv(path: Path, delimiter: str = ",") -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh, delimiter=delimiter))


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


def circ_stats(values) -> tuple[float, float, float]:
    arr = np.asarray([num(v) for v in values], dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return float("nan"), float("nan"), float("nan")
    z = np.exp(1j * np.radians(arr))
    mean = math.degrees(math.atan2(z.mean().imag, z.mean().real)) % 360.0
    dev = ((arr - mean + 180.0) % 360.0) - 180.0
    radius = min(max(float(abs(z.mean())), 1e-15), 1.0)
    circ_std = math.degrees(math.sqrt(-2.0 * math.log(radius))) if radius < 1.0 else 0.0
    return mean, float(np.max(np.abs(dev))), float(circ_std)


def wrap180(angle: float) -> float:
    return (angle + 180.0) % 360.0 - 180.0


def read_params(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    rows = read_csv(path, delimiter=";")
    return {row.get("Параметр", ""): row.get("Значение", "") for row in rows}


def collect_movie04() -> tuple[list[dict], list[dict], list[str]]:
    series_rows: list[dict] = []
    impact_rows: list[dict] = []
    warnings: list[str] = []

    folders = sorted(
        [p for p in M04.glob("video*") if p.is_dir() and p.name[5:].isdigit()],
        key=lambda p: int(p.name[5:]),
    )
    if not folders:
        raise SystemExit(f"не найдены папки video* в {M04}")

    for folder in folders:
        video_num = int(folder.name[5:])
        video = folder.name
        params = read_params(folder / "params.csv")
        full_verdict = params.get("full_verdict", "N/A")
        table_freq = num(params.get("table_freq_real", ""))
        series_path = folder / "cad" / "series.csv"
        impacts_path = folder / "cad" / "series_impacts.csv"
        if not series_path.exists():
            warnings.append(f"{video}: нет series.csv")
            continue
        series = read_csv(series_path)
        impacts = read_csv(impacts_path) if impacts_path.exists() else []

        impacts_by_series: dict[str, list[dict]] = {}
        for row in impacts:
            sid = str(row.get("series_id", "")).strip()
            impacts_by_series.setdefault(sid, []).append(row)

        diagnostic = video_num == 6
        quality = QUALITY_NOTE.get(video_num, full_verdict)
        for row in series:
            sid = str(row.get("series_id", "")).strip()
            n_impacts = int(num(row.get("n_impacts", "")))
            f_hz = num(row.get("freq_real_hz", ""))
            phase = num(row.get("phase_mean_deg", ""))
            phase_max = num(row.get("phase_max_dev_deg", ""))
            phase_std = num(row.get("phase_std_deg", ""))
            imp_rows = impacts_by_series.get(sid, [])
            phases = [num(r.get("phase_deg", "")) for r in imp_rows]
            calc_mean, calc_max, calc_std = circ_stats(phases)

            if not np.isfinite(phase):
                phase = calc_mean
            if not np.isfinite(phase_max):
                phase_max = calc_max
            if not np.isfinite(phase_std):
                phase_std = calc_std
            if np.isfinite(phase) and np.isfinite(calc_mean):
                diff = abs(wrap180(phase - calc_mean))
                if diff > 0.05:
                    warnings.append(
                        f"{video} S{sid}: published phase {phase:.3f} vs impacts {calc_mean:.3f} "
                        f"(diff {diff:.3f}°)"
                    )
            if len(imp_rows) != n_impacts:
                warnings.append(
                    f"{video} S{sid}: n_impacts={n_impacts}, в series_impacts {len(imp_rows)}"
                )
            if not np.isfinite(f_hz) or not np.isfinite(phase):
                warnings.append(f"{video} S{sid}: нет конечной частоты/фазы")
                continue

            series_rows.append(
                dict(
                    dataset=DATASET_M04,
                    source=str(series_path.relative_to(ROOT)),
                    video=video,
                    video_num=video_num,
                    series_id=sid,
                    impact_from=row.get("impact_from", ""),
                    impact_to=row.get("impact_to", ""),
                    n_impacts=n_impacts,
                    t0_video_s=row.get("t0_video", ""),
                    t1_video_s=row.get("t1_video", ""),
                    period_video_s=row.get("period_video_s", ""),
                    period_real_s=row.get("period_real_s", ""),
                    f_hz=f"{f_hz:.6f}",
                    f_nominal_hz=f"{table_freq:.6f}" if np.isfinite(table_freq) else "",
                    phase_deg=f"{phase:.6f}",
                    phase_max_dev_deg=f"{phase_max:.6f}" if np.isfinite(phase_max) else "",
                    phase_std_deg=f"{phase_std:.6f}" if np.isfinite(phase_std) else "",
                    ratio_mean=row.get("ratio_mean", ""),
                    ratio_std=row.get("ratio_std", ""),
                    full_verdict=full_verdict,
                    diagnostic="1" if diagnostic else "0",
                    quality_note=quality,
                    series_min_impacts=params.get("series_min_impacts", ""),
                    impact_list=";".join(str(r.get("impact_id", "")) for r in imp_rows),
                )
            )

            for order, impact in enumerate(imp_rows, 1):
                imp_phase = num(impact.get("phase_deg", ""))
                if not np.isfinite(imp_phase):
                    warnings.append(f"{video} S{sid}: у удара {impact.get('impact_id')} нет фазы")
                    continue
                impact_rows.append(
                    dict(
                        dataset=DATASET_M04,
                        source=str(impacts_path.relative_to(ROOT)),
                        video=video,
                        video_num=video_num,
                        series_id=sid,
                        impact_id=impact.get("impact_id", ""),
                        order=order,
                        t_video_s=impact.get("t_video", ""),
                        t_real_s=impact.get("t_real", ""),
                        f_hz=f"{f_hz:.6f}",
                        phase_deg=f"{imp_phase:.6f}",
                        phase_dev_from_mean_deg=f"{wrap180(imp_phase - phase):.6f}",
                        f_inst_real_hz="",
                        full_verdict=full_verdict,
                        diagnostic="1" if diagnostic else "0",
                        quality_note=quality,
                    )
                )
    return series_rows, impact_rows, warnings


def collect_movie02_exp() -> tuple[list[dict], list[dict], list[str]]:
    series_rows: list[dict] = []
    impact_rows: list[dict] = []
    warnings: list[str] = []
    series_path = M02E / "cad" / "series.csv"
    impacts_path = M02E / "cad" / "series_impacts.csv"
    series = read_csv(series_path)
    impacts = read_csv(impacts_path)

    freq_by_series: dict[str, float] = {}
    for row in series:
        sid = str(row.get("series_id", "")).strip()
        n_impacts = int(num(row.get("n_impacts", "")))
        f_hz = num(row.get("f_mean_real_hz", ""))
        phase = num(row.get("phase_mean_deg", ""))
        phase_max = num(row.get("phase_max_dev_deg", ""))
        phase_std = num(row.get("phase_circ_std_deg", ""))
        if np.isfinite(f_hz):
            freq_by_series[sid] = f_hz
        imp_rows = [r for r in impacts if str(r.get("series_id", "")).strip() == sid]
        phases = [num(r.get("phase_deg", "")) for r in imp_rows]
        calc_mean, calc_max, calc_std = circ_stats(phases)
        if not np.isfinite(phase):
            phase = calc_mean
        if not np.isfinite(phase_max):
            phase_max = calc_max
        if not np.isfinite(phase_std):
            phase_std = calc_std
        if np.isfinite(phase) and np.isfinite(calc_mean):
            diff = abs(wrap180(phase - calc_mean))
            if diff > 0.05:
                warnings.append(
                    f"movie02_exp {sid}: published phase {phase:.3f} vs impacts {calc_mean:.3f} "
                    f"(diff {diff:.3f}°)"
                )
        if len(imp_rows) != n_impacts:
            warnings.append(f"movie02_exp {sid}: n_impacts={n_impacts}, в impacts {len(imp_rows)}")
        if not np.isfinite(f_hz) or not np.isfinite(phase):
            warnings.append(f"movie02_exp {sid}: нет конечной частоты/фазы")
            continue
        series_rows.append(
            dict(
                dataset=DATASET_EXP,
                source=str(series_path.relative_to(ROOT)),
                video="movie02_exp",
                video_num="",
                series_id=sid,
                impact_from=row.get("first_impact", ""),
                impact_to=row.get("last_impact", ""),
                n_impacts=n_impacts,
                t0_video_s=row.get("t_start_video_s", ""),
                t1_video_s=row.get("t_end_video_s", ""),
                period_video_s=row.get("T_mean_video_s", ""),
                period_real_s=row.get("T_mean_real_s", ""),
                f_hz=f"{f_hz:.6f}",
                f_nominal_hz="",
                phase_deg=f"{phase:.6f}",
                phase_max_dev_deg=f"{phase_max:.6f}" if np.isfinite(phase_max) else "",
                phase_std_deg=f"{phase_std:.6f}" if np.isfinite(phase_std) else "",
                ratio_mean="",
                ratio_std="",
                full_verdict="published",
                diagnostic="0",
                quality_note="movie02_exp: min_impacts=4, k=16; near-miss не включён",
                series_min_impacts="4",
                impact_list=row.get("impact_ids", ""),
            )
        )

    for row in impacts:
        sid = str(row.get("series_id", "")).strip()
        f_hz = freq_by_series.get(sid, float("nan"))
        phase = num(row.get("phase_deg", ""))
        if not np.isfinite(f_hz) or not np.isfinite(phase):
            warnings.append(f"movie02_exp {sid}: удар {row.get('impact_id')} без f/phase")
            continue
        f_inst_real = num(row.get("f_inst_video_hz", "")) * 16.0
        impact_rows.append(
            dict(
                dataset=DATASET_EXP,
                source=str(impacts_path.relative_to(ROOT)),
                video="movie02_exp",
                video_num="",
                series_id=sid,
                impact_id=row.get("impact_id", ""),
                order=row.get("order", ""),
                t_video_s=row.get("t_video_s", ""),
                t_real_s=row.get("t_real_s", ""),
                f_hz=f"{f_hz:.6f}",
                phase_deg=f"{phase:.6f}",
                phase_dev_from_mean_deg=f"{num(row.get('phase_dev_deg', '')):.6f}",
                f_inst_real_hz=f"{f_inst_real:.6f}" if np.isfinite(f_inst_real) else "",
                full_verdict="published",
                diagnostic="0",
                quality_note="movie02_exp: min_impacts=4, k=16",
            )
        )
    return series_rows, impact_rows, warnings


def check_movie03() -> dict:
    """Проверка критерием movie02_exp: есть ли в movie03 1T-серии (min 3)."""
    result: dict = {}
    for tag in ("v1", "v2"):
        calib_path = M03 / "cad" / f"calib_{tag}.json"
        meas_path = M03 / "cad" / f"measurements_{tag}.csv"
        if not calib_path.exists() or not meas_path.exists():
            result[tag] = {"error": "нет calib/measurements"}
            continue
        calib = json.loads(calib_path.read_text(encoding="utf-8"))
        period = float(calib.get("table_period_s", float("nan")))
        freq_real = 16.0 / period if np.isfinite(period) and period > 0 else float("nan")
        rows = read_csv(meas_path)
        impacts = [r for r in rows if (r.get("row_type") or "").strip() == "impact"]
        times = np.array([num(r.get("t_video", "")) for r in impacts], dtype=float)
        phases = np.array([num(r.get("phase_deg", "")) for r in impacts], dtype=float)
        intervals = []
        for i in range(len(times) - 1):
            dt = float(times[i + 1] - times[i])
            ratio = dt / period if period and np.isfinite(period) else float("nan")
            intervals.append(
                {
                    "i": i + 1,
                    "dt_video_s": round(dt, 6),
                    "T_video_s": round(period, 6),
                    "ratio": round(ratio, 6) if np.isfinite(ratio) else None,
                    "valid_1T": bool(np.isfinite(ratio) and abs(ratio - 1.0) <= 0.10 + 1e-9),
                }
            )
        valid = [iv["valid_1T"] for iv in intervals]
        max_run_impacts = 1 if len(valid) else 0
        run = 0
        for ok in valid:
            run = run + 1 if ok else 0
            max_run_impacts = max(max_run_impacts, run + 1 if ok else 1)
        series_min3 = 0
        best_phase_dev = None
        for i in range(len(impacts)):
            for j in range(i + 2, len(impacts)):
                if not all(valid[i:j]):
                    continue
                ph = phases[i : j + 1]
                if not np.all(np.isfinite(ph)):
                    continue
                _, maxdev, _ = circ_stats(ph)
                if np.isfinite(maxdev) and (best_phase_dev is None or maxdev < best_phase_dev):
                    best_phase_dev = maxdev
                if np.isfinite(maxdev) and maxdev <= 20.0 + 1e-9:
                    series_min3 += 1
        result[tag] = {
            "video": calib.get("video"),
            "n_impacts": len(impacts),
            "table_period_video_s": round(period, 6),
            "table_freq_real_hz": round(freq_real, 4),
            "n_intervals_1T": int(sum(valid)),
            "max_run_impacts": int(max_run_impacts),
            "series_min3": int(series_min3),
            "best_phase_max_dev_deg": round(best_phase_dev, 3) if best_phase_dev is not None else None,
            "intervals": intervals,
            "note": "1T-серий >=3 ударов нет" if series_min3 == 0 else "есть 1T-серии",
        }
    return result


def build_plot_data(series_rows: list[dict], impact_rows: list[dict]):
    video_nums = sorted({int(r["video_num"]) for r in series_rows if str(r["video_num"]).isdigit()})
    cmap = plt.get_cmap("tab20")
    palette = [cmap(i % 20) for i in range(len(video_nums))]
    color_by_video = {v: palette[i] for i, v in enumerate(video_nums)}
    return video_nums, color_by_video


def style_axes(ax, show_xlabel: bool) -> None:
    ax.set_xlim(6.05, 11.05)
    ax.set_ylim(-8, 368)
    ax.set_yticks(np.arange(0, 361, 45))
    ax.set_xticks(np.arange(6, 12, 1))
    ax.grid(True, which="major", color="#c9c9c9", linewidth=0.6, alpha=0.75)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylabel("фаза удара, °")
    if show_xlabel:
        ax.set_xlabel("частота стола f = 16 / T, Гц")


def scatter_series(ax, series_rows: list[dict], color_by_video: dict[int, tuple]) -> None:
    for row in series_rows:
        f = num(row["f_hz"])
        phase = num(row["phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase):
            continue
        if row["dataset"] == DATASET_EXP:
            ax.scatter(
                [f], [phase], s=78, marker="s", facecolor="#111111", edgecolor="#111111",
                linewidth=1.0, zorder=5, alpha=0.95,
            )
            continue
        video_num = int(row["video_num"])
        color = color_by_video[video_num]
        diagnostic = row["diagnostic"] == "1"
        full_fail = row["full_verdict"] == "FAIL"
        edge = "black" if full_fail else color
        lw = 1.5 if full_fail else 0.9
        if diagnostic:
            ax.scatter(
                [f], [phase], s=90, marker="o", facecolor="none", edgecolor=color,
                linewidth=1.6, zorder=6,
            )
            ax.scatter([f], [phase], s=42, marker="x", color=color, linewidth=1.8, zorder=7)
        else:
            ax.scatter(
                [f], [phase], s=72, marker="o", facecolor=color, edgecolor=edge,
                linewidth=lw, zorder=5, alpha=0.95,
            )


def scatter_impacts(ax, impact_rows: list[dict], color_by_video: dict[int, tuple]) -> None:
    for row in impact_rows:
        f = num(row["f_hz"])
        phase = num(row["phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase):
            continue
        if row["dataset"] == DATASET_EXP:
            ax.scatter(
                [f], [phase], s=19, marker="s", facecolor="#111111",
                edgecolor="none", alpha=0.55, zorder=4,
            )
            continue
        video_num = int(row["video_num"])
        color = color_by_video[video_num]
        diagnostic = row["diagnostic"] == "1"
        if diagnostic:
            ax.scatter([f], [phase], s=20, marker="x", color=color, alpha=0.8, zorder=5)
        else:
            ax.scatter(
                [f], [phase], s=17, marker="o", facecolor=color,
                edgecolor="none", alpha=0.62, zorder=4,
            )


def add_series_labels(ax, series_rows: list[dict]) -> None:
    """Подписать каждое видео один раз у первой серии."""
    seen: set[int] = set()
    for row in series_rows:
        if row["dataset"] != DATASET_M04:
            continue
        video_num = int(row["video_num"])
        if video_num in seen:
            continue
        seen.add(video_num)
        f = num(row["f_hz"])
        phase = num(row["phase_deg"])
        if not np.isfinite(f) or not np.isfinite(phase):
            continue
        label = f"v{video_num}"
        dx, dy = 4, 4
        if video_num == 6:
            dx, dy = 6, -10
        ax.annotate(
            label, (f, phase), xytext=(dx, dy), textcoords="offset points",
            fontsize=7, color="#333333", zorder=8,
        )


def legend_handles(series_rows: list[dict], color_by_video: dict[int, tuple]) -> tuple[list, list[str]]:
    handles: list = []
    labels: list[str] = []
    video_nums = [int(r["video_num"]) for r in series_rows if r["dataset"] == DATASET_M04]
    for video_num in sorted(set(video_nums)):
        color = color_by_video[video_num]
        diagnostic = any(
            r["dataset"] == DATASET_M04 and int(r["video_num"]) == video_num and r["diagnostic"] == "1"
            for r in series_rows
        )
        if diagnostic:
            handles.append(Line2D([0], [0], marker="x", color=color, linestyle="None", markersize=6))
            labels.append(f"v{video_num} (диагностика)")
        else:
            handles.append(
                Line2D([0], [0], marker="o", color="none", markerfacecolor=color,
                       markeredgecolor=color, linestyle="None", markersize=7)
            )
            labels.append(f"v{video_num}")
    handles.append(
        Line2D([0], [0], marker="s", color="none", markerfacecolor="#111111",
               markeredgecolor="#111111", linestyle="None", markersize=7)
    )
    labels.append("movie02_exp")
    handles.append(
        Line2D([0], [0], marker="o", color="none", markerfacecolor="white",
               markeredgecolor="black", linestyle="None", markersize=7, markeredgewidth=1.5)
    )
    labels.append("полный FAIL (обводка)")
    return handles, labels


def get_counts(series_rows: list[dict], impact_rows: list[dict]) -> dict:
    counts = {
        "movie04": {"series": 0, "impacts": 0, "videos_with_series": 0},
        "movie02_exp": {"series": 0, "impacts": 0, "videos_with_series": 1},
        "total": {"series": len(series_rows), "impacts": len(impact_rows)},
    }
    for row in series_rows:
        key = "movie04" if row["dataset"] == DATASET_M04 else "movie02_exp"
        counts[key]["series"] += 1
    for row in impact_rows:
        key = "movie04" if row["dataset"] == DATASET_M04 else "movie02_exp"
        counts[key]["impacts"] += 1
    counts["movie04"]["videos_with_series"] = len(
        {row["video"] for row in series_rows if row["dataset"] == DATASET_M04}
    )
    return counts


def make_combined_figure(series_rows, impact_rows, color_by_video):
    fig, axes = plt.subplots(
        2, 1, figsize=(12.8, 8.8), sharex=True,
        gridspec_kw={"height_ratios": [1.08, 0.92]},
    )
    ax1, ax2 = axes

    scatter_series(ax1, series_rows, color_by_video)
    add_series_labels(ax1, series_rows)
    style_axes(ax1, show_xlabel=False)
    ax1.set_title(
        "Средняя фаза 1T-серии: одна точка на серию",
        fontsize=11, loc="left", pad=6,
    )

    scatter_impacts(ax2, impact_rows, color_by_video)
    style_axes(ax2, show_xlabel=True)
    ax2.set_title(
        "Фазы отдельных ударов внутри этих 1T-серий: одна точка на удар",
        fontsize=11, loc="left", pad=6,
    )

    handles, labels = legend_handles(series_rows, color_by_video)
    fig.legend(
        handles, labels, loc="lower center", ncol=7, fontsize=7.4,
        frameon=False, bbox_to_anchor=(0.5, 0.035), handletextpad=0.35,
        columnspacing=1.1,
    )
    counts = get_counts(series_rows, impact_rows)
    ax1.text(
        0.985, 0.965,
        f"movie04: {counts['movie04']['series']} серии / {counts['movie04']['impacts']} ударов\n"
        f"movie02_exp: {counts['movie02_exp']['series']} серии / {counts['movie02_exp']['impacts']} ударов\n"
        f"всего: {counts['total']['series']} серий / {counts['total']['impacts']} ударов\n"
        "аппроксимации нет",
        transform=ax1.transAxes, ha="right", va="top", fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#cccccc", alpha=0.9),
    )
    ax2.text(
        0.985, 0.04,
        "movie03: 0 серий 1T — не включён\nvideo12: 0 серий 1T",
        transform=ax2.transAxes, ha="right", va="bottom", fontsize=7.2,
        color="#555555",
    )
    fig.suptitle(
        "Фаза удара в 1T-серии от частоты стола (k = 16)",
        fontsize=14, y=0.975,
    )
    fig.text(
        0.012, 0.012,
        "0° — переход стола снизу вверх через среднее положение. "
        "Ось X — измеренная локальная частота серии; без линий тренда и фитов.",
        fontsize=7.8, color="#444444",
    )
    fig.subplots_adjust(left=0.075, right=0.985, top=0.925, bottom=0.18, hspace=0.16)
    fig.savefig(FIG / "phase_vs_freq.svg")
    fig.savefig(PIC / "phase_vs_freq.png", dpi=170)
    plt.close(fig)


def make_single_figure(series_rows, impact_rows, color_by_video, level: str):
    fig, ax = plt.subplots(figsize=(11.6, 6.1))
    if level == "series":
        scatter_series(ax, series_rows, color_by_video)
        add_series_labels(ax, series_rows)
        ax.set_title("Средняя фаза 1T-серии от частоты стола", fontsize=12, loc="left")
        out = FIG / "phase_vs_freq_series.svg"
        handles, labels = legend_handles(series_rows, color_by_video)
        ax.legend(
            handles, labels, loc="upper left", bbox_to_anchor=(0.01, 0.99),
            fontsize=6.8, frameon=True, framealpha=0.9, ncol=2,
        )
        style_axes(ax, show_xlabel=True)
    elif level == "impacts":
        scatter_impacts(ax, impact_rows, color_by_video)
        ax.set_title("Фазы отдельных ударов в 1T-сериях от частоты стола", fontsize=12, loc="left")
        out = FIG / "phase_vs_freq_impacts.svg"
        handles, labels = legend_handles(series_rows, color_by_video)
        ax.legend(
            handles, labels, loc="upper left", bbox_to_anchor=(0.01, 0.99),
            fontsize=6.8, frameon=True, framealpha=0.9, ncol=2,
        )
        style_axes(ax, show_xlabel=True)
    else:
        raise ValueError(level)
    fig.text(
        0.01, 0.01,
        "0° — переход стола снизу вверх через среднее; k=16; без аппроксимации.",
        fontsize=7.6, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(out)
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)
    CAD.mkdir(parents=True, exist_ok=True)

    s04, i04, w04 = collect_movie04()
    s02, i02, w02 = collect_movie02_exp()
    series_rows = s04 + s02
    impact_rows = i04 + i02
    warnings = w04 + w02
    m03 = check_movie03()

    series_fields = [
        "dataset", "source", "video", "video_num", "series_id", "impact_from", "impact_to",
        "n_impacts", "t0_video_s", "t1_video_s", "period_video_s", "period_real_s",
        "f_hz", "f_nominal_hz", "phase_deg", "phase_max_dev_deg", "phase_std_deg",
        "ratio_mean", "ratio_std", "full_verdict", "diagnostic", "quality_note",
        "series_min_impacts", "impact_list",
    ]
    impact_fields = [
        "dataset", "source", "video", "video_num", "series_id", "impact_id", "order",
        "t_video_s", "t_real_s", "f_hz", "phase_deg", "phase_dev_from_mean_deg",
        "f_inst_real_hz", "full_verdict", "diagnostic", "quality_note",
    ]
    write_csv(CAD / "phase_vs_freq_series.csv", series_rows, series_fields)
    write_csv(CAD / "phase_vs_freq_impacts.csv", impact_rows, impact_fields)

    # Длинная таблица оба уровня для удобства внешних потребителей.
    long_rows = []
    for row in series_rows:
        long_rows.append(
            dict(
                level="series", dataset=row["dataset"], video=row["video"], series_id=row["series_id"],
                impact_id="", f_hz=row["f_hz"], phase_deg=row["phase_deg"],
                n_impacts=row["n_impacts"], phase_max_dev_deg=row["phase_max_dev_deg"],
                phase_std_deg=row["phase_std_deg"], full_verdict=row["full_verdict"],
                diagnostic=row["diagnostic"], quality_note=row["quality_note"],
            )
        )
    for row in impact_rows:
        long_rows.append(
            dict(
                level="impact", dataset=row["dataset"], video=row["video"], series_id=row["series_id"],
                impact_id=row["impact_id"], f_hz=row["f_hz"], phase_deg=row["phase_deg"],
                n_impacts="", phase_max_dev_deg="", phase_std_deg="",
                full_verdict=row["full_verdict"], diagnostic=row["diagnostic"],
                quality_note=row["quality_note"],
            )
        )
    write_csv(
        CAD / "phase_vs_freq.csv", long_rows,
        ["level", "dataset", "video", "series_id", "impact_id", "f_hz", "phase_deg",
         "n_impacts", "phase_max_dev_deg", "phase_std_deg", "full_verdict", "diagnostic",
         "quality_note"],
    )

    video_nums, color_by_video = build_plot_data(series_rows, impact_rows)
    make_combined_figure(series_rows, impact_rows, color_by_video)
    make_single_figure(series_rows, impact_rows, color_by_video, "series")
    make_single_figure(series_rows, impact_rows, color_by_video, "impacts")

    freqs = np.array([num(r["f_hz"]) for r in series_rows if np.isfinite(num(r["f_hz"]))])
    phases = np.array([num(r["phase_deg"]) for r in series_rows if np.isfinite(num(r["phase_deg"]))])
    counts = get_counts(series_rows, impact_rows)
    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sources": {
            "movie04": str(M04.relative_to(ROOT)),
            "movie02_exp": str(M02E.relative_to(ROOT)),
            "movie03": str(M03.relative_to(ROOT)),
        },
        "counts": counts,
        "video_nums_with_series": video_nums,
        "freq_hz": {"min": float(freqs.min()), "max": float(freqs.max())},
        "phase_deg": {"min": float(phases.min()), "max": float(phases.max())},
        "series_min_impacts": {
            "movie04": 3,
            "movie02_exp": 4,
            "note": "пороги взяты из опубликованных результатов, не пересчитывались",
        },
        "movie03_check": m03,
        "warnings": warnings,
        "outputs": [
            "cad/phase_vs_freq_series.csv",
            "cad/phase_vs_freq_impacts.csv",
            "cad/phase_vs_freq.csv",
            "fig/phase_vs_freq.svg",
            "fig/phase_vs_freq_series.svg",
            "fig/phase_vs_freq_impacts.svg",
            "pic/phase_vs_freq.png",
        ],
    }
    (CAD / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    (CAD / "movie03_check.json").write_text(json.dumps(m03, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"серий: {counts['total']['series']} (movie04 {counts['movie04']['series']}, "
          f"movie02_exp {counts['movie02_exp']['series']})")
    print(f"ударов: {counts['total']['impacts']} (movie04 {counts['movie04']['impacts']}, "
          f"movie02_exp {counts['movie02_exp']['impacts']})")
    print(f"f: {freqs.min():.3f}…{freqs.max():.3f} Гц; phase: {phases.min():.1f}…{phases.max():.1f}°")
    print("movie03:", {k: (v.get("n_impacts"), v.get("n_intervals_1T"), v.get("series_min3"))
                        for k, v in m03.items()})
    if warnings:
        print("предупреждения:")
        for warning in warnings:
            print(" -", warning)
    else:
        print("предупреждений нет")


if __name__ == "__main__":
    main()
