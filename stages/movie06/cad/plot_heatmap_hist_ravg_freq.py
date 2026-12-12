#!/usr/bin/env python3
"""Совмещённая диаграмма: гистограмма r_avg + частота по второй оси.

Основная панель — 2D-гистограмма (тепловая карта):
  x = log2(r_avg), те же бины, что и в hist_ravg_all_triples (0.25 декады);
  y = f_real, бины 0.25 Гц;
  цвет = число троек в ячейке.

Сверху и справа — маргинальные гистограммы: сумма по f и сумма по r_avg.
Слева сверху, таким образом, воспроизводится обычная гистограмма числа
троек от r_avg, а частота добавлена вдоль второй оси.
"""
from __future__ import annotations

import csv
import json
import math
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
IN = CAD / "period2_check_all_triples.csv"
ALL_POINTS = CAD / "all_points.csv"
DPI = 220

X_LO, X_HI, X_STEP = -2.5, 4.5, 0.25   # log2(r_avg), как в отдельной гистограмме
F_MIN, F_MAX, F_STEP = 6.0, 12.0, 0.25  # Гц
QS = (0.5, 1.0, 2.0, 4.0)
TICKS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)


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


def main() -> None:
    fmap = {}
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8")):
        if r.get("source") != "movie04":
            continue
        f = num(r.get("f_real_hz"))
        if math.isfinite(f):
            fmap[(r["video"], r["impact_id"])] = f

    lx, fy = [], []
    n_no_f = 0
    for r in csv.DictReader(open(IN, encoding="utf-8")):
        ra = num(r.get("r_avg"))
        if not (math.isfinite(ra) and ra > 0):
            continue
        fs = [fmap.get((r["video"], r[k]))
              for k in ("id_i", "id_i1", "id_i2")]
        fs = [x for x in fs if x is not None and math.isfinite(x)]
        if not fs:
            n_no_f += 1
            continue
        lx.append(math.log2(ra))
        fy.append(float(np.mean(fs)))
    lx = np.array(lx, float)
    fy = np.array(fy, float)

    xedges = np.arange(X_LO, X_HI + X_STEP * 0.5, X_STEP)
    fedges = np.arange(F_MIN, F_MAX + F_STEP * 0.5, F_STEP)
    mask = ((lx >= X_LO) & (lx <= X_HI)
            & (fy >= F_MIN) & (fy <= F_MAX))
    h, _, _ = np.histogram2d(lx[mask], fy[mask], bins=(xedges, fedges))

    fig = plt.figure(figsize=(11.5, 8.2), dpi=DPI)
    gs = fig.add_gridspec(2, 3, width_ratios=[4.4, 0.14, 1.0],
                          height_ratios=[1.0, 3.4],
                          hspace=0.07, wspace=0.10)
    ax_main = fig.add_subplot(gs[1, 0])
    ax_top = fig.add_subplot(gs[0, 0], sharex=ax_main)
    ax_cb = fig.add_subplot(gs[1, 1])
    ax_right = fig.add_subplot(gs[1, 2], sharey=ax_main)

    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    masked = np.ma.masked_where(h.T == 0, h.T)
    vmax = max(int(h.max()), 1)
    im = ax_main.imshow(masked, origin="lower", aspect="auto",
                        extent=[X_LO, X_HI, F_MIN, F_MAX], cmap=cmap,
                        vmin=0, vmax=vmax, interpolation="nearest")
    for q in QS:
        ax_main.axvline(np.log2(q), color="#2166ac", linewidth=0.8,
                        linestyle=":")
        ax_main.text(np.log2(q), F_MIN + 0.08, f"{q:g}T", rotation=90,
                     ha="right", va="bottom", fontsize=7, color="#2166ac")
    ax_main.set_xlim(X_LO, X_HI)
    ax_main.set_ylim(F_MIN, F_MAX)
    ax_main.set_xticks([np.log2(q) for q in TICKS],
                       labels=[f"{q:g}" for q in TICKS])
    ax_main.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax_main.set_ylabel("f_real, Гц")
    ax_main.grid(True, color="#d0d0d0", linewidth=0.4, alpha=0.5)
    ax_main.set_axisbelow(False)
    ax_main.text(0.01, 0.985, "цвет — число троек в ячейке",
                 transform=ax_main.transAxes, ha="left", va="top",
                 fontsize=7.5,
                 bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                           edgecolor="#cccccc", alpha=0.85))
    cb = fig.colorbar(im, cax=ax_cb)
    cb.set_label("количество троек", fontsize=8.0)

    # верхняя маргиналь = та же гистограмма числа троек от r_avg
    total_x = h.sum(axis=1)
    ax_top.bar(xedges[:-1], total_x, width=X_STEP, align="edge",
               color="#4c72b0", edgecolor="white", linewidth=0.3)
    for q in QS:
        ax_top.axvline(np.log2(q), color="#2166ac", linewidth=0.8,
                       linestyle=":")
    ax_top.set_ylabel("троек", fontsize=8.5)
    ax_top.tick_params(labelbottom=False)
    ax_top.grid(True, axis="y", color="#d8d8d8", linewidth=0.5)
    ax_top.set_title(f"Всего троек в диапазоне f: {int(total_x.sum())} "
                     f"(вне f-диапазона: {int((~mask).sum())})",
                     loc="left", fontsize=9)

    # правая маргиналь = распределение по частоте
    total_f = h.sum(axis=0)
    ax_right.barh(fedges[:-1], total_f, height=F_STEP, align="edge",
                  color="#9ecae1", edgecolor="white", linewidth=0.3)
    ax_right.yaxis.tick_right()
    ax_right.set_xlabel("троек", fontsize=8.5)
    ax_right.grid(True, axis="x", color="#d8d8d8", linewidth=0.5)

    fig.suptitle("Гистограмма числа троек от r_avg с частотой по второй оси "
                 f"(f = {F_MIN:g}…{F_MAX:g} Гц, бины {F_STEP:g} Гц)",
                 fontsize=12.0, y=0.965)
    fig.savefig(FIG / "heatmap_hist_ravg_freq.svg", bbox_inches="tight")
    fig.savefig(PIC / "heatmap_hist_ravg_freq.png", bbox_inches="tight")
    plt.close(fig)

    with open(CAD / "heatmap_hist_ravg_freq.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["log2_r_lo", "log2_r_hi", "r_lo", "r_hi",
                    "f_lo", "f_hi", "count"])
        for i in range(len(xedges) - 1):
            for j in range(len(fedges) - 1):
                c = int(h[i, j])
                if c == 0:
                    continue
                w.writerow([f"{xedges[i]:.3f}", f"{xedges[i+1]:.3f}",
                            f"{2 ** xedges[i]:.6f}", f"{2 ** xedges[i+1]:.6f}",
                            f"{fedges[j]:.2f}", f"{fedges[j+1]:.2f}", c])

    peak_i, peak_j = np.unravel_index(np.argmax(h), h.shape)
    summary = {
        "source": "stages/movie06/cad/period2_check_all_triples.csv + f_real_hz",
        "x": "log2(r_avg)",
        "y": "mean f_real of triple, Hz",
        "n_triples": int(len(lx)),
        "n_no_frequency": n_no_f,
        "n_in_range": int(mask.sum()),
        "n_out_of_f_range": int((~mask).sum()),
        "x_bins": {"lo": X_LO, "hi": X_HI, "step": X_STEP},
        "f_bins": {"lo": F_MIN, "hi": F_MAX, "step": F_STEP},
        "peak_cell": {
            "r_avg": float(2 ** (0.5 * (xedges[peak_i] + xedges[peak_i + 1]))),
            "f_hz": float(0.5 * (fedges[peak_j] + fedges[peak_j + 1])),
            "count": int(h[peak_i, peak_j]),
        },
        "marginal_x_median": float(np.median(lx[mask])),
        "marginal_f_median": float(np.median(fy[mask])),
        "checks": {
            "sum_counts": int(h.sum()) == int(mask.sum()),
            "positive": int(mask.sum()) > 0,
        },
    }
    (CAD / "heatmap_hist_ravg_freq_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "heatmap_hist_ravg_freq.svg",
              PIC / "heatmap_hist_ravg_freq.png",
              CAD / "heatmap_hist_ravg_freq.csv",
              CAD / "heatmap_hist_ravg_freq_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
