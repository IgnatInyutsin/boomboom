#!/usr/bin/env python3
"""Точки режимов r_left × r_right с окрасом по плотности.

Та же выборка, что в mode_map_stable_plus_segments_heatmap:
- CV(f) <= 7.5 % — все точки;
- остальные — только stable-фрагменты;
- исключены video1, video6, video7, video12.
Цвет — локальная плотность KDE, нормированная внутри панели.
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from scipy.stats import gaussian_kde

from mode_map_gamma import video_gamma

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
STAGES = STAGE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
IMPACTS = CAD / "mode_map_impacts.csv"
ALL_POINTS = CAD / "all_points.csv"
FRAGMENTS = STAGES / "movie05" / "frequency_fragments" / "cad" / "fragments.csv"
FRAG_IMPACTS = STAGES / "movie05" / "frequency_fragments" / "cad" / "fragment_impacts.csv"
DPI = 200
LO, HI = -2.5, 3.5
TICKS = [0.25, 0.5, 1.0, 2.0, 4.0]
CV_MAX = 0.075
EXCLUDE = {1, 6, 7, 12}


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


def load_stats() -> tuple[dict[str, dict], dict[tuple[str, str], float]]:
    vals = defaultdict(list)
    fmap = {}
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8")):
        if r.get("source") != "movie04":
            continue
        f = num(r.get("f_real_hz"))
        if math.isfinite(f):
            fmap[(r["video"], r["impact_id"])] = f
            if r.get("used_main") == "1":
                vals[r["video"]].append(f)
    stats = {}
    for v, a in vals.items():
        x = np.array(a, float)
        mean = float(np.mean(x))
        std = float(np.std(x, ddof=1)) if len(x) > 1 else 0.0
        stats[v] = {"mean": mean, "std": std,
                    "cv": std / mean if mean > 0 else float("inf")}
    return stats, fmap


def stable_ids() -> tuple[dict[str, set[str]], dict[str, int]]:
    stable = {(r["video"], r["fragment"]) for r in
              csv.DictReader(open(FRAGMENTS, encoding="utf-8"))
              if r.get("stable") == "1"}
    counts = defaultdict(set)
    for v, fr in stable:
        counts[v].add(fr)
    ids = defaultdict(set)
    for r in csv.DictReader(open(FRAG_IMPACTS, encoding="utf-8")):
        if (r["video"], r["fragment"]) in stable:
            ids[r["video"]].add(str(r["impact_id"]).strip())
    return ids, {v: len(s) for v, s in counts.items()}


def main() -> None:
    stats, fmap = load_stats()
    gamma_v = video_gamma()
    segids, nfrag = stable_ids()
    by_video = defaultdict(list)
    for r in csv.DictReader(open(IMPACTS, encoding="utf-8")):
        a, b = num(r.get("r_left")), num(r.get("r_right"))
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            by_video[r["video"]].append((r["impact_id"],
                                         math.log2(a), math.log2(b)))
    selected = {}
    modes = {}
    for v, pts in by_video.items():
        if int(v[5:]) in EXCLUDE:
            continue
        if stats.get(v, {}).get("cv", float("inf")) <= CV_MAX:
            selected[v] = pts
            modes[v] = "all"
        else:
            selected[v] = [p for p in pts if p[0] in segids.get(v, set())]
            modes[v] = "stable_segments"
    panel_f = {}
    for v, pts in selected.items():
        fs = [fmap.get((v, p[0])) for p in pts]
        fs = [f for f in fs if f is not None and math.isfinite(f)]
        panel_f[v] = (float(np.mean(fs)) if fs
                      else stats.get(v, {}).get("mean", float("inf")))
    videos = sorted(selected, key=lambda v: (panel_f[v], int(v[5:])))

    fig, axes = plt.subplots(3, 3, figsize=(15.5, 14.0), dpi=DPI,
                             sharex=True, sharey=True)
    axes = axes.ravel()
    cmap = plt.cm.viridis
    norm = Normalize(vmin=0.0, vmax=1.0)
    outside = {}
    for ax, v in zip(axes, videos):
        pts = selected[v]
        x = np.array([p[1] for p in pts], float)
        y = np.array([p[2] for p in pts], float)
        m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
        outside[v] = int(np.sum(~m))
        x, y = x[m], y[m]
        dens = np.zeros(len(x), float)
        if len(x) >= 10:
            try:
                kde = gaussian_kde(np.vstack([x, y]), bw_method=0.22)
                dens = kde(np.vstack([x, y]))
                if dens.max() > 0:
                    dens = dens / dens.max()
            except Exception:
                dens = np.zeros(len(x), float)
        ax.scatter(x, y, c=dens, cmap=cmap, norm=norm, s=18,
                   alpha=0.82, edgecolor="none", zorder=3)
        ax.plot([LO, HI], [LO, HI], color="#222222", linewidth=0.9,
                linestyle="--", zorder=2)
        for q in TICKS:
            t = np.log2(q)
            ax.axvline(t, color="#9ecae1", linewidth=0.6,
                       linestyle=":", zorder=1)
            ax.axhline(t, color="#9ecae1", linewidth=0.6,
                       linestyle=":", zorder=1)
        ax.set_xlim(LO, HI)
        ax.set_ylim(LO, HI)
        ax.set_xticks([np.log2(q) for q in TICKS],
                      labels=[f"{q:g}" for q in TICKS])
        ax.set_yticks([np.log2(q) for q in TICKS],
                      labels=[f"{q:g}" for q in TICKS])
        st = stats.get(v, {})
        if modes[v] == "all":
            extra = f"все точки, CV={st.get('cv', float('nan')) * 100:.1f}%"
        else:
            extra = f"stable-участки: {nfrag.get(v, 0)} фрагм."
        ax.set_title(f"{v}, f_ср≈{panel_f[v]:.2f} Гц, "
                     f"Γ_med≈{gamma_v.get(v, float('nan')):.2f}, "
                     f"N={len(selected[v])}, {extra}",
                     fontsize=8.0, loc="left")
        ax.tick_params(axis="both", labelsize=7)
        ax.set_aspect("equal")
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-3:]:
        ax.set_xlabel("r_left = Δt/T до удара", fontsize=9)
    for ax in axes[::3]:
        ax.set_ylabel("r_right = Δt/T после удара", fontsize=9)
    fig.subplots_adjust(left=0.06, right=0.90, top=0.93, bottom=0.06,
                        wspace=0.18, hspace=0.22)
    cax = fig.add_axes([0.92, 0.15, 0.015, 0.70])
    sm = ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    cb = fig.colorbar(sm, cax=cax)
    cb.set_label("локальная плотность (норм. внутри панели)", fontsize=9)
    fig.suptitle("Карта режимов: точки, цвет — плотность; стабильные видео "
                 "полностью, отсеянные — stable-участки; без video1,6,7,12",
                 fontsize=12.5, y=0.985)
    fig.savefig(FIG / "mode_map_stable_plus_segments_density.svg")
    fig.savefig(PIC / "mode_map_stable_plus_segments_density.png")
    plt.close(fig)

    summary = {
        "source": "stages/movie06/cad/mode_map_impacts.csv + movie05/frequency_fragments",
        "x": "r_left = dt/T before impact",
        "y": "r_right = dt/T after impact",
        "color": "local KDE density, normalized per panel",
        "excluded_by_user": [f"video{i}" for i in sorted(EXCLUDE)],
        "order": videos,
        "modes": modes,
        "n_points": {v: len(selected[v]) for v in videos},
        "n_stable_fragments": {v: nfrag.get(v, 0) for v in videos},
        "n_outside_log_range": outside,
        "panel_f_mean_hz": panel_f,
        "panel_gamma_median": {v: gamma_v.get(v) for v in videos},
        "checks": {
            "nine_panels": len(videos) == 9,
            "sorted_by_panel_f": all(panel_f[videos[i]] <= panel_f[videos[i + 1]]
                                     for i in range(len(videos) - 1)),
        },
    }
    (CAD / "mode_map_stable_plus_segments_density_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "mode_map_stable_plus_segments_density.svg",
              PIC / "mode_map_stable_plus_segments_density.png",
              CAD / "mode_map_stable_plus_segments_density_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("order:", videos)


if __name__ == "__main__":
    main()
