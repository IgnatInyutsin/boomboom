#!/usr/bin/env python3
"""График медианы фазы удара от частоты стола и диагностика фрагментов."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
FIG = STAGE / "fig"
PIC = STAGE / "pic"
CAD = STAGE / "cad"

sys.path.insert(0, str(HERE))
import build_fragments as bf  # noqa: E402


def num(value) -> float:
    try:
        text = str(value).strip()
        return float(text) if text not in ("", "nan", "None") else float("nan")
    except ValueError:
        return float("nan")


def read_rows() -> list[dict]:
    with open(CAD / "fragments.csv", newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def video_index(v: str) -> int:
    try:
        return int(v.replace("video", ""))
    except ValueError:
        return 999


def main_plot(rows: list[dict]) -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    plot_rows = [r for r in rows
                 if r["plot_class"] in ("main", "low_n")
                 and np.isfinite(num(r["phase_median_deg"]))
                 and np.isfinite(num(r["f_real_med"]))]
    videos = sorted({r["video"] for r in plot_rows}, key=video_index)
    cmap = plt.get_cmap("tab20")
    colors = {v: cmap(i % 20) for i, v in enumerate(videos)}

    fig, ax = plt.subplots(figsize=(12.4, 6.9))
    for v in videos:
        for r in [x for x in plot_rows if x["video"] == v]:
            x = num(r["f_real_med"])
            y = num(r["phase_median_deg"])
            n = int(num(r["n_impacts"]))
            trend_lo = num(r["f_real_trend_min"])
            trend_hi = num(r["f_real_trend_max"])
            if not (np.isfinite(trend_lo) and np.isfinite(trend_hi)):
                trend_lo = trend_hi = x
            size = 22.0 + 3.2 * n
            if r["plot_class"] == "main":
                ax.errorbar([x], [y], xerr=[[max(0.0, x - trend_lo)],
                                           [max(0.0, trend_hi - x)]],
                            fmt="o", ms=np.sqrt(size), color=colors[v],
                            mfc=colors[v], mec="white", mew=0.55,
                            ecolor=colors[v], elinewidth=0.7, capsize=1.8,
                            alpha=0.92, zorder=3)
            else:
                ax.errorbar([x], [y], xerr=[[max(0.0, x - trend_lo)],
                                           [max(0.0, trend_hi - x)]],
                            fmt="o", ms=np.sqrt(size), color=colors[v],
                            mfc="none", mec=colors[v], mew=1.1,
                            ecolor=colors[v], elinewidth=0.6, capsize=1.4,
                            alpha=0.8, zorder=3)

    ax.axhline(0.0, color="#888888", lw=0.8, ls=(0, (4, 3)), zorder=1)
    ax.axhline(360.0, color="#888888", lw=0.8, ls=(0, (4, 3)), zorder=1)
    ax.set_xlim(left=min(num(r["f_real_med"]) for r in plot_rows) - 0.35,
                right=max(num(r["f_real_med"]) for r in plot_rows) + 0.35)
    ax.set_ylim(-12.0, 372.0)
    ax.set_yticks(np.arange(0, 361, 45))
    ax.set_xlabel("частота стола, Гц (реальная, ×16)")
    ax.set_ylabel("медиана фазы удара, °")
    ax.set_title("Медиана фазы удара от частоты стола: фрагменты ≥ 20 с",
                 fontsize=12.5, loc="left")
    ax.grid(True, color="#cccccc", lw=0.6, alpha=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    top = ax.secondary_xaxis("top", functions=(lambda f: f / 16.0,
                                               lambda f: f * 16.0))
    top.set_xlabel("видео-частота, Гц", fontsize=9, color="#555555")

    n_main = sum(r["plot_class"] == "main" for r in plot_rows)
    n_low = sum(r["plot_class"] == "low_n" for r in plot_rows)
    delta = json.loads((CAD / "summary.json").read_text(encoding="utf-8"))[
        "method"]["delta_rel"]
    ax.text(0.012, 0.975,
            f"фрагментов: {len(plot_rows)}  (заполнено {n_main}, полых {n_low})\n"
            f"порог смены частоты: {delta:.0%}\n"
            "фаза 0° и 360° — одно и то же",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.2,
            bbox=dict(boxstyle="round,pad=0.38", facecolor="white",
                      edgecolor="#cccccc", alpha=0.93))
    ax.text(0.99, 0.975,
            "размер маркера ∝ числу ударов\n"
            "полый — 5…9 ударов",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.2,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#cccccc", alpha=0.93))

    handles = [Line2D([0], [0], marker="o", color="none",
                      markerfacecolor=colors[v], markeredgecolor="white",
                      linestyle="None", markersize=6.2, label=v)
               for v in videos]
    ax.legend(handles=handles, loc="lower right", fontsize=7.2, ncol=2,
              frameon=True, framealpha=0.94, title="видео")

    fig.text(0.012, 0.012,
             "Источник: movie04 table.csv + impacts.csv; фаза пересчитана по "
             "переходам стола; video6 исключён; аппроксимации нет.",
             fontsize=7.7, color="#444444")
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(FIG / "phase_median_vs_freq.svg")
    fig.savefig(PIC / "phase_median_vs_freq.png", dpi=175)
    plt.close(fig)


def diagnostic_plots(rows: list[dict]) -> None:
    by_video: dict[str, list[dict]] = {}
    for r in rows:
        by_video.setdefault(r["video"], []).append(r)
    for v in sorted(by_video, key=video_index):
        t, y, valid, interp = bf.read_table(v)
        cycles, _ = bf.build_cycles(t, bf.hampel(y, 2), interp)
        rs_by = bf.cycles_by_run(cycles)
        fig, ax = plt.subplots(figsize=(11.8, 4.2))
        raw_t, raw_f = [], []
        for rs in rs_by.values():
            raw_t.extend([c["mid"] for c in rs])
            raw_f.extend([c["f"] * bf.K for c in rs])
        ax.scatter(raw_t, raw_f, s=8, color="#b8b8b8", alpha=0.65,
                   label="цикл 1/T", zorder=2)
        for rs in rs_by.values():
            for b in bf.make_blocks(rs):
                ax.plot([b["t0"], b["t1"]], [b["f"] * bf.K] * 2,
                        color="#222222", lw=1.5, zorder=4)
                ax.plot((b["t0"] + b["t1"]) / 2, b["f"] * bf.K, "o",
                        color="#111111", ms=3.2, zorder=5)
        ymin, ymax = ax.get_ylim()
        for r in by_video[v]:
            t0, t1 = num(r["t0_video"]), num(r["t1_video"])
            cls = r["plot_class"]
            color = {"main": "#b7e1b0", "low_n": "#ffe3a1"}.get(cls)
            if color:
                ax.axvspan(t0, t1, color=color, alpha=0.38, zorder=0)
            ax.axvline(t0, color="#666666", lw=0.65, ls=(0, (3, 3)), zorder=1)
        ax.axvline(max(num(r["t1_video"]) for r in by_video[v]),
                   color="#666666", lw=0.65, ls=(0, (3, 3)), zorder=1)
        # отметки ударов — короткие красные штрихи у нижней границы
        imp = bf.read_csv(bf.MOVIE04 / v / "cad" / "impacts.csv")
        for r in imp:
            tt = bf.num(r.get("t_video"))
            if np.isfinite(tt):
                ax.plot([tt, tt], [ymin, ymin + 0.08 * (ymax - ymin)],
                        color="#d62728", lw=0.65, alpha=0.8, zorder=3)
        ax.set_xlim(0, max(num(r["t1_video"]) for r in by_video[v]) + 2)
        ax.set_ylabel("частота стола, Гц")
        ax.set_xlabel("время видео, с")
        ax.set_title(f"{v}: 10-с блоки частоты, границы фрагментов и удары "
                     f"(зелёный — main, жёлтый — low_n)", fontsize=10.2, loc="left")
        ax.grid(True, color="#d5d5d5", lw=0.55, alpha=0.8)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        handles = [
            Line2D([0], [0], marker="o", color="none", markerfacecolor="#b8b8b8",
                   linestyle="None", markersize=4, label="цикл 1/T"),
            Line2D([0], [0], color="#222222", lw=1.5, label="10-с блок"),
            Line2D([0], [0], color="#d62728", lw=0.8, label="удары"),
        ]
        ax.legend(handles=handles, loc="upper right", fontsize=7.4)
        fig.tight_layout()
        fig.savefig(FIG / f"segments_{v}.svg")
        plt.close(fig)


def main() -> None:
    rows = read_rows()
    if not rows:
        raise SystemExit("нет fragments.csv")
    main_plot(rows)
    diagnostic_plots(rows)
    print(f"графиков: 1 основной + {len({r['video'] for r in rows})} диагностических")


if __name__ == "__main__":
    main()
