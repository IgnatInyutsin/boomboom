#!/usr/bin/env python3
"""Poincaré section (z_rel, v_rel) при phi=0 для всех video1…video13.

Использует готовые функции из plot_poincare_zv_videos.py.
Подписи: средняя/медианная реальная частота f=16/T по used_main.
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
DPI = 200
VIDEOS = tuple(range(1, 14))

# Импорт соседнего скрипта (он не запускает main при импорте).
import sys
sys.path.insert(0, str(HERE))
from plot_poincare_zv_videos import load, compute  # noqa: E402


def frequencies() -> dict[int, dict]:
    rows = list(csv.DictReader(open(CAD / "all_points.csv", encoding="utf-8")))
    out = {}
    for video in VIDEOS:
        vals = []
        for r in rows:
            if r.get("video") != f"video{video}":
                continue
            if r.get("used_main", "").strip() != "1":
                continue
            try:
                f = float(r.get("f_real_hz", ""))
            except ValueError:
                continue
            if math.isfinite(f) and f > 0:
                vals.append(f)
        out[video] = {
            "mean": float(np.mean(vals)) if vals else None,
            "median": float(np.median(vals)) if vals else None,
            "n": len(vals),
        }
    return out


def main() -> None:
    freqs = frequencies()
    videos = tuple(sorted(
        VIDEOS,
        key=lambda v: (freqs[v]["mean"] is None,
                       freqs[v]["mean"] if freqs[v]["mean"] is not None else 1e9,
                       v),
    ))
    results = {}
    for video in videos:
        d = load(video)
        res = compute(d)
        results[video] = res
        rows = res["rows"]
        x = np.array([r["z_rel_mm"] for r in rows], float)
        y = np.array([r["v_rel_m_s"] for r in rows], float)
        fmean = freqs[video]["mean"]
        title = (f"video{video}, f_ср≈{fmean:.2f} Гц, N={len(rows)}"
                 if fmean is not None else f"video{video}, N={len(rows)}")
        if video == 6:
            title += " (диаг.)"
        # individual
        fig, ax = plt.subplots(figsize=(7.4, 5.8), dpi=DPI)
        ax.scatter(x, y, s=22, color="#1f4e79", alpha=0.7,
                   edgecolor="none", zorder=3)
        ax.axhline(0.0, color="#999999", linewidth=0.6)
        ax.axvline(0.0, color="#999999", linewidth=0.6)
        ax.set_xlabel("z_ball − z_table, мм")
        ax.set_ylabel("v_ball − v_table, м/с")
        ax.set_title(f"video{video}: Poincaré section при φ=0", loc="left")
        ax.grid(True, color="#d8d8d8", linewidth=0.6)
        ax.set_axisbelow(True)
        ax.text(0.015, 0.975,
                f"переходов: {len(res['crossings'])}\n"
                f"точек: {len(rows)}\nпропущено: {res['skipped']}\n"
                + (f"f_ср = {fmean:.3f} Гц\n" if fmean is not None else ""),
                transform=ax.transAxes, ha="left", va="top", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                          edgecolor="#bbbbbb", alpha=0.92))
        fig.tight_layout()
        fig.savefig(FIG / f"video{video}_poincare_zv_phi0.svg")
        fig.savefig(PIC / f"video{video}_poincare_zv_phi0.png")
        plt.close(fig)
        # csv
        with open(CAD / f"video{video}_poincare_zv_phi0.csv", "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["t_cross", "t_frame",
                                               "z_rel_mm", "v_rel_m_s"])
            w.writeheader()
            for r in rows:
                w.writerow({k: f"{v:.6f}" for k, v in r.items()})
        summary = {
            "video": f"video{video}",
            "section": "phi=0 (upward mean crossing of table)",
            "period_s": d["period"],
            "f_real_mean_hz": freqs[video]["mean"],
            "f_real_median_hz": freqs[video]["median"],
            "n_freq_points": freqs[video]["n"],
            "n_crossings": len(res["crossings"]),
            "n_points": len(rows),
            "n_skipped_no_ball": res["skipped"],
            "z_rel_range_mm": [float(np.min(x)), float(np.max(x))] if len(x) else None,
            "v_rel_range_m_s": [float(np.min(y)), float(np.max(y))] if len(y) else None,
            "checks": {
                "crossings_positive": len(res["crossings"]) > 0,
                "points_le_crossings": len(rows) <= len(res["crossings"]),
                "all_finite": bool(np.all(np.isfinite(x)) and np.all(np.isfinite(y))),
            },
        }
        (CAD / f"video{video}_poincare_zv_phi0_summary.json").write_text(
            json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"video{video}: crossings={len(res['crossings'])}, "
              f"points={len(rows)}, skipped={res['skipped']}, "
              f"f_mean={freqs[video]['mean']}")

    # Общий grid 4×4
    allx = np.concatenate([np.array([r["z_rel_mm"] for r in results[v]["rows"]])
                           for v in videos if results[v]["rows"]])
    ally = np.concatenate([np.array([r["v_rel_m_s"] for r in results[v]["rows"]])
                           for v in videos if results[v]["rows"]])
    xlo, xhi = float(np.min(allx)), float(np.max(allx))
    ylo, yhi = float(np.min(ally)), float(np.max(ally))
    padx = 0.04 * (xhi - xlo + 1e-9)
    pady = 0.04 * (yhi - ylo + 1e-9)
    fig, axes = plt.subplots(4, 4, figsize=(22.0, 18.0), dpi=DPI,
                             sharex=True, sharey=True)
    axes = axes.ravel()
    for ax, video in zip(axes, videos):
        rows = results[video]["rows"]
        x = np.array([r["z_rel_mm"] for r in rows], float)
        y = np.array([r["v_rel_m_s"] for r in rows], float)
        ax.scatter(x, y, s=12, color="#1f4e79", alpha=0.6,
                   edgecolor="none", zorder=3)
        ax.axhline(0.0, color="#aaaaaa", linewidth=0.5)
        ax.axvline(0.0, color="#aaaaaa", linewidth=0.5)
        fmean = freqs[video]["mean"]
        title = (f"video{video}, f_ср≈{fmean:.2f} Гц, N={len(rows)}"
                 if fmean is not None else f"video{video}, N={len(rows)}")
        if video == 6:
            title += " (диаг.)"
        ax.set_title(title, fontsize=9, loc="left")
        ax.grid(True, color="#e0e0e0", linewidth=0.5)
        ax.set_xlim(xlo - padx, xhi + padx)
        ax.set_ylim(ylo - pady, yhi + pady)
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-4:]:
        ax.set_xlabel("z_ball − z_table, мм", fontsize=9)
    for ax in axes[::4]:
        ax.set_ylabel("v_ball − v_table, м/с", fontsize=9)
    fig.suptitle("Poincaré section при φ=0: все video1…video13; "
                 "панели отсортированы по средней f=16/T", fontsize=14, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(FIG / "poincare_zv_all_videos.svg")
    fig.savefig(PIC / "poincare_zv_all_videos.png")
    plt.close(fig)
    print("grid:", (FIG / "poincare_zv_all_videos.svg").stat().st_size, "байт")
    print("быстрые сводки: cad/videoN_poincare_zv_phi0_summary.json")


if __name__ == "__main__":
    main()
