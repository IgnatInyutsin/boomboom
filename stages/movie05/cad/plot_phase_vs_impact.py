#!/usr/bin/env python3
"""Фаза φ от номера удара: по одному графику на каждое видео movie04.

Читает уже рассчитанные данные:
  stages/movie05/cad/cos_phase_vs_impact.csv
  stages/movie05/cad/cos_phase_vs_impact_summary.json

Берутся только строки used=1 своего видео; Y — phase_deg (фаза
пересчитана по table.csv).  Медианная реальная частота стола
f_real = 16/T берётся из summary.json (by_video[*].freq_hz_median).

Выход — только внутри stages/movie05:
  fig/phase_vs_impact_video1.svg … video13.svg
  pic/phase_vs_impact_video1.png … video13.png
  fig/phase_vs_impact_grid.svg
  pic/phase_vs_impact_grid.png

Grid — сетка small multiples 4×4 (13 панелей, последняя пустая),
а не наложение видео на одни оси.  Аппроксимации нет; линия только
соединяет последовательные удары.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

STAGE = Path(__file__).resolve().parents[1]
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
CSV_PATH = CAD / "cos_phase_vs_impact.csv"
SUMMARY_PATH = CAD / "cos_phase_vs_impact_summary.json"

VIDEOS = tuple(f"video{i}" for i in range(1, 14))
DIAGNOSTIC = {"video6"}
Y_MIN, Y_MAX = 0.0, 360.0


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def nice_xticks(x: np.ndarray) -> np.ndarray:
    if len(x) == 0:
        return np.array([])
    lo, hi = float(np.min(x)), float(np.max(x))
    locator = MaxNLocator(nbins=14, integer=True)
    ticks = locator.tick_values(lo, hi)
    return ticks[(ticks >= lo) & (ticks <= hi)]


def diag_suffix(video: str) -> str:
    return " — диагностическое" if video in DIAGNOSTIC else ""


def plot_one(rows: list[dict], summary: dict, video: str) -> int:
    points = [r for r in rows if r["video"] == video and r["used"] == "1"]
    points.sort(key=lambda r: float(r["impact_id"]))
    if not points:
        return 0
    x = np.array([float(r["impact_id"]) for r in points], float)
    y = np.array([float(r["phase_deg"]) for r in points], float)
    stats = summary["by_video"][video]
    freq = float(stats["freq_hz_median"])
    color = "#d95f02" if video in DIAGNOSTIC else "#1f77b4"
    linestyle = (0, (5, 3)) if video in DIAGNOSTIC else "-"

    fig, ax = plt.subplots(figsize=(10.6, 4.7))
    ax.plot(x, y, color=color, linewidth=0.9, linestyle=linestyle,
            alpha=0.55, zorder=2)
    if video in DIAGNOSTIC:
        ax.scatter(x, y, s=34, color=color, marker="x",
                   linewidths=1.1, alpha=0.95, zorder=3)
    else:
        ax.scatter(x, y, s=26, color=color, marker="o",
                   edgecolor="white", linewidth=0.4,
                   alpha=0.92, zorder=3)

    ax.set_ylim(Y_MIN, Y_MAX)
    ax.set_yticks([0, 90, 180, 270, 360])
    ax.axhline(0.0, color="#555555", linewidth=1.0, zorder=1)
    ax.axhline(360.0, color="#555555", linewidth=1.0, zorder=1)
    ax.grid(True, color="#d0d0d0", linewidth=0.5, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.set_xlabel("номер удара (id из impacts.csv)")
    ax.set_ylabel("фаза φ, градусы")
    ax.set_title(
        f"{video}: фаза φ от номера удара{diag_suffix(video)}; "
        f"f_real = {freq:.2f} Гц; точек {len(points)}",
        fontsize=11.6, loc="left",
    )
    ax.set_xlim(float(np.min(x)) - 2.0, float(np.max(x)) + 2.0)
    ax.set_xticks(nice_xticks(x))
    ax.text(
        0.99, 0.97,
        f"использовано {len(points)} из {stats['impacts_total']}; "
        f"пропущено {stats['skipped']}",
        transform=ax.transAxes, ha="right", va="top", fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                  edgecolor="#cccccc", alpha=0.9),
    )
    fig.text(
        0.012, 0.012,
        "φ пересчитана по table.csv (Hampel k=2, переходы z снизу вверх); "
        "0° и 360° — одна и та же фаза; линия соединяет соседние удары, "
        "аппроксимации нет.",
        fontsize=7.2, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(FIG / f"phase_vs_impact_{video}.svg")
    fig.savefig(PIC / f"phase_vs_impact_{video}.png", dpi=170)
    plt.close(fig)
    return len(points)


def plot_grid(rows: list[dict], summary: dict) -> None:
    """Одна картинка: сетка 4×4, по панели на видео, последняя пустая."""
    ncols, nrows = 4, 4
    fig, axes = plt.subplots(nrows, ncols, figsize=(22.0, 16.0),
                             sharex=False, sharey=True)
    axes_flat = axes.ravel()
    for idx, video in enumerate(VIDEOS):
        ax = axes_flat[idx]
        points = [r for r in rows if r["video"] == video and r["used"] == "1"]
        points.sort(key=lambda r: float(r["impact_id"]))
        stats = summary["by_video"][video]
        freq = float(stats["freq_hz_median"])
        diagnostic = video in DIAGNOSTIC
        color = "#d95f02" if diagnostic else "#1f77b4"
        if points:
            x = np.array([float(r["impact_id"]) for r in points], float)
            y = np.array([float(r["phase_deg"]) for r in points], float)
            ax.plot(x, y, color=color, linewidth=1.0,
                    linestyle=(0, (5, 3)) if diagnostic else "-",
                    alpha=0.6, zorder=2)
            if diagnostic:
                ax.scatter(x, y, s=18, color=color, marker="x",
                           linewidths=0.9, alpha=0.95, zorder=3)
            else:
                ax.scatter(x, y, s=13, color=color, marker="o",
                           edgecolor="white", linewidth=0.25,
                           alpha=0.9, zorder=3)
            ax.set_xlim(float(np.min(x)) - 2.0, float(np.max(x)) + 2.0)
            ax.set_xticks(nice_xticks(x))
        else:
            ax.set_xlim(0, 1)
            ax.set_xticks([])
        ax.set_ylim(Y_MIN, Y_MAX)
        ax.set_yticks([0, 90, 180, 270, 360])
        ax.axhline(0.0, color="#555555", linewidth=0.9, zorder=1)
        ax.axhline(360.0, color="#555555", linewidth=0.9, zorder=1)
        ax.grid(True, color="#d0d0d0", linewidth=0.45, alpha=0.7)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(axis="both", labelsize=8)
        title = f"{video}: f_real = {freq:.2f} Гц, n = {len(points)}"
        if diagnostic:
            title += " — диагностика"
        ax.set_title(title, fontsize=10.5, loc="left")
    for idx in range(len(VIDEOS), len(axes_flat)):
        axes_flat[idx].set_visible(False)

    fig.suptitle(
        "Фаза φ от номера удара: все 13 видео movie04 "
        "(13 отдельных панелей, без аппроксимации)",
        fontsize=15, x=0.01, ha="left", y=0.995,
    )
    fig.text(0.5, 0.012, "номер удара (impact_id)",
             ha="center", va="bottom", fontsize=12)
    fig.text(0.006, 0.5, "фаза φ, °",
             ha="left", va="center", rotation="vertical", fontsize=12)
    fig.text(
        0.5, 0.002,
        "Точки — удары; тонкая линия соединяет соседние удары; "
        "0° и 360° — одна фаза; video6 — оранжевый/пунктир (диагностика).",
        ha="center", va="bottom", fontsize=8.5, color="#444444",
    )
    fig.tight_layout(rect=(0.012, 0.028, 1, 0.975), h_pad=1.4, w_pad=1.0)
    fig.savefig(FIG / "phase_vs_impact_grid.svg")
    fig.savefig(PIC / "phase_vs_impact_grid.png", dpi=240)
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    rows = read_csv(CSV_PATH)
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))

    total = 0
    print("видео   точек   f_real, Гц")
    for video in VIDEOS:
        n = plot_one(rows, summary, video)
        total += n
        freq = float(summary["by_video"][video]["freq_hz_median"])
        print(f"{video:>6} {n:>7} {freq:>10.2f}")

    plot_grid(rows, summary)
    print(f"итого точек: {total}")
    missing = [v for v in VIDEOS
               if not (PIC / f"phase_vs_impact_{v}.png").exists()
               or not (FIG / f"phase_vs_impact_{v}.svg").exists()]
    assert not missing, f"нет файлов: {missing}"
    empty = [v for v in VIDEOS
             if (PIC / f"phase_vs_impact_{v}.png").stat().st_size == 0
             or (FIG / f"phase_vs_impact_{v}.svg").stat().st_size == 0]
    assert not empty, f"пустые файлы: {empty}"
    for path in [FIG / "phase_vs_impact_grid.svg",
                 PIC / "phase_vs_impact_grid.png"]:
        assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
    print("файлы созданы: 13 phase SVG, 13 phase PNG, grid SVG/PNG")


if __name__ == "__main__":
    main()
