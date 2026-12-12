#!/usr/bin/env python3
"""Тепловая карта режимов: стабильные по частоте видео + стабильные участки.

- video с CV(f) <= 7.5 %: все точки;
- остальные: только удары внутри stable-фрагментов frequency_fragments;
- video6: нет stable-фрагментов, панель пустая.
Каждая панель нормирована на своё N; сортировка по средней f.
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
STEP = 0.25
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
        stats[v] = {"n": len(x), "mean": mean, "std": std,
                    "cv": std / mean if mean > 0 else float("inf")}
    return stats, fmap


def stable_ids() -> tuple[dict[str, set[str]], dict[str, int]]:
    stable = {(r["video"], r["fragment"]) for r in
              csv.DictReader(open(FRAGMENTS, encoding="utf-8"))
              if r.get("stable") == "1"}
    counts = defaultdict(set)
    for r in stable:
        counts[r[0]].add(r[1])
    ids = defaultdict(set)
    for r in csv.DictReader(open(FRAG_IMPACTS, encoding="utf-8")):
        key = (r["video"], r["fragment"])
        if key in stable:
            ids[r["video"]].add(str(r["impact_id"]).strip())
    return ids, {v: len(s) for v, s in counts.items()}


def main() -> None:
    stats, fmap = load_stats()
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
        cv = stats.get(v, {}).get("cv", float("inf"))
        if cv <= CV_MAX:
            selected[v] = pts
            modes[v] = "all"
        elif v == "video6":
            selected[v] = []
            modes[v] = "none"
        else:
            selected[v] = [p for p in pts if p[0] in segids.get(v, set())]
            modes[v] = "stable_segments"
    # video6 может отсутствовать в by_video — всё равно показываем
    for v in stats:
        if int(v[5:]) in EXCLUDE:
            continue
        if v not in selected:
            selected[v] = []
            modes[v] = "none"
    selected = {v: p for v, p in selected.items()
                if int(v[5:]) not in EXCLUDE}
    modes = {v: m for v, m in modes.items() if int(v[5:]) not in EXCLUDE}
    panel_f = {}
    for v, pts in selected.items():
        fs = [fmap.get((v, p[0])) for p in pts]
        fs = [f for f in fs if f is not None and math.isfinite(f)]
        if fs:
            panel_f[v] = float(np.mean(fs))
        else:
            panel_f[v] = stats.get(v, {}).get("mean", float("inf"))
    videos = sorted(selected, key=lambda v: (panel_f[v], int(v[5:])))
    xe = np.arange(LO, HI + STEP * 0.5, STEP)
    mats = {}
    vmax = 0.0
    outside = {}
    for v in videos:
        pts = selected[v]
        if not pts:
            mats[v] = None
            outside[v] = 0
            continue
        x = np.array([p[1] for p in pts], float)
        y = np.array([p[2] for p in pts], float)
        m = (x >= LO) & (x <= HI) & (y >= LO) & (y <= HI)
        outside[v] = int(np.sum(~m))
        h, _, _ = np.histogram2d(x[m], y[m], bins=(xe, xe))
        pct = h / len(pts) * 100.0
        mats[v] = pct
        vmax = max(vmax, float(pct.max()))
    vmax = max(vmax, 1.0)

    ncol = 3
    nrow = 3
    fig, axes = plt.subplots(nrow, ncol, figsize=(15.5, 14.0), dpi=DPI,
                             sharex=True, sharey=True)
    axes = axes.ravel()
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    im = None
    for ax, v in zip(axes, videos):
        if mats[v] is None:
            ax.set_xlim(LO, HI)
            ax.set_ylim(LO, HI)
            ax.text(0.5, 0.5, "нет stable-фрагментов ≥20 с",
                    transform=ax.transAxes, ha="center", va="center",
                    fontsize=9, color="#777777")
            ax.set_xticks([np.log2(q) for q in TICKS],
                          labels=[f"{q:g}" for q in TICKS])
            ax.set_yticks([np.log2(q) for q in TICKS],
                          labels=[f"{q:g}" for q in TICKS])
        else:
            masked = np.ma.masked_where(mats[v].T == 0, mats[v].T)
            im = ax.imshow(masked, origin="lower", aspect="auto",
                           extent=[LO, HI, LO, HI], cmap=cmap,
                           vmin=0, vmax=vmax, interpolation="nearest", zorder=2)
            ax.plot([LO, HI], [LO, HI], color="#222222", linewidth=0.9,
                    linestyle="--", zorder=3)
            for q in TICKS:
                t = np.log2(q)
                ax.axvline(t, color="#2166ac", linewidth=0.6,
                           linestyle=":", zorder=3)
                ax.axhline(t, color="#2166ac", linewidth=0.6,
                           linestyle=":", zorder=3)
            ax.set_xlim(LO, HI)
            ax.set_ylim(LO, HI)
            ax.set_xticks([np.log2(q) for q in TICKS],
                          labels=[f"{q:g}" for q in TICKS])
            ax.set_yticks([np.log2(q) for q in TICKS],
                          labels=[f"{q:g}" for q in TICKS])
        st = stats.get(v, {})
        if modes[v] == "all":
            extra = f"CV={st.get('cv', float('nan')) * 100:.1f}%, все точки"
        elif modes[v] == "stable_segments":
            extra = f"стабильные участки: {nfrag.get(v, 0)} фрагм."
        else:
            extra = "нет участков"
        title = (f"{v}, f_ср≈{panel_f[v]:.2f} Гц, N={len(selected[v])}, "
                 f"{extra}")
        ax.set_title(title, fontsize=8.2, loc="left")
        ax.tick_params(axis="both", labelsize=7)
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-ncol:]:
        ax.set_xlabel("r_left = Δt/T до удара", fontsize=9)
    for ax in axes[::ncol]:
        ax.set_ylabel("r_right = Δt/T после удара", fontsize=9)
    fig.subplots_adjust(left=0.05, right=0.90, top=0.94, bottom=0.05,
                        wspace=0.18, hspace=0.22)
    cax = fig.add_axes([0.92, 0.15, 0.015, 0.70])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("доля ударов в ячейке, % (внутри панели)", fontsize=9)
    fig.suptitle("Тепловая карта режимов: стабильные видео полностью, "
                 "отсеянные — только stable-участки; без video1, video6, "
                 "video7, video12; сортировка по средней f",
                 fontsize=12.5, y=0.985)
    fig.savefig(FIG / "mode_map_stable_plus_segments_heatmap.svg")
    fig.savefig(PIC / "mode_map_stable_plus_segments_heatmap.png")
    plt.close(fig)

    summary = {
        "source": "stages/movie06/cad/mode_map_impacts.csv + movie05/frequency_fragments",
        "criterion_all": f"CV(f) <= {CV_MAX:.3f} uses all points",
        "criterion_excluded": "only impacts inside fragments with stable=1 (spread <=5%, duration >=20 s)",
        "excluded_by_user": [f"video{i}" for i in sorted(EXCLUDE)],
        "order": videos,
        "panel_f_mean_hz": panel_f,
        "modes": modes,
        "n_points": {v: len(selected[v]) for v in videos},
        "n_stable_fragments": {v: nfrag.get(v, 0) for v in videos},
        "n_outside_log_range": outside,
        "checks": {
            "nine_panels_after_exclusion": len(videos) == 9,
            "sorted_by_panel_f": all(panel_f[videos[i]] <= panel_f[videos[i + 1]]
                                     for i in range(len(videos) - 1)),
        },
    }
    (CAD / "mode_map_stable_plus_segments_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "mode_map_stable_plus_segments_heatmap.svg",
              PIC / "mode_map_stable_plus_segments_heatmap.png",
              CAD / "mode_map_stable_plus_segments_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("order:", videos)
    print("modes:", modes)


if __name__ == "__main__":
    main()
