#!/usr/bin/env python3
"""e от относительной скорости сближения, раздельно по направлению движения стола.

Источник e:
  stages/movie05/e_recalc_all/all_impacts.csv
  поля: video, id, t_video, e, approach_video (мм/с видео-времени)

Источник фазы:
  stages/movie05/cad/cos_phase_vs_impact.csv
  поля: video, impact_id, phase_deg, used

Сопоставление по (video, impact_id). Строки без фазы или с used != 1
пропускаются и считаются. Берутся только события с e < 1.

  x = approach_real_m_s = approach_video * K / 1000,  K = 16
  y = e
  c = cos(phase_deg)

  c > 0  -> table_up   (v_table > 0, стол движется вверх)
  c < 0  -> table_down (v_table < 0, стол движется вниз)
  c = 0  -> cos_zero   (на график не наносится, считается)

Для каждой группы — OLS e = a*x + b на [x_min, x_max] группы,
Pearson r, R², n, a, b.

График: одна фигура, две отдельные панели (table_up | table_down),
общие диапазоны X и Y, в каждой панели свои точки, своя МНК-линия
и подпись; горизонталь e = 1.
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
ROOT = STAGE.parents[1]
FIG = STAGE / "fig"
PIC = STAGE / "pic"
SRC_E = ROOT / "movie05" / "e_recalc_all" / "all_impacts.csv"
SRC_PHASE = ROOT / "movie05" / "cad" / "cos_phase_vs_impact.csv"
K = 16.0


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


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def ols(x: np.ndarray, y: np.ndarray) -> dict:
    """МНК y = a*x + b, Пирсон r, R² = r²."""
    a, b = (float(v) for v in np.polyfit(x, y, 1))
    r = float(np.corrcoef(x, y)[0, 1]) if len(x) > 2 else float("nan")
    return dict(a=a, b=b, r=r, r2=r * r, n=int(len(x)),
                x_min=float(np.min(x)), x_max=float(np.max(x)))


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    # --- сопоставление e и фазы -----------------------------------------
    e_rows = read_csv(SRC_E)
    phase_rows = read_csv(SRC_PHASE)
    phase_map = {(r["video"], r["impact_id"]): r for r in phase_rows}

    n_total = len(e_rows)
    n_skipped = 0
    n_matched = 0
    n_e_ge_1 = 0
    points = []
    for r in e_rows:
        video = r.get("video", "")
        impact_id = r.get("id", "")
        p = phase_map.get((video, impact_id))
        if p is None or p.get("used", "").strip() != "1":
            n_skipped += 1
            continue
        ph = num(p.get("phase_deg"))
        e = num(r.get("e"))
        av = num(r.get("approach_video"))
        if not (np.isfinite(ph) and np.isfinite(e) and np.isfinite(av)):
            n_skipped += 1
            continue
        n_matched += 1
        if e >= 1.0:
            n_e_ge_1 += 1
            continue
        try:
            tvid = float(r.get("t_video"))
        except (TypeError, ValueError):
            tvid = float("nan")
        points.append(dict(
            video=video, impact_id=impact_id,
            t_video=tvid, e=e,
            approach_video_mm_s=av,
            approach_real_m_s=av * K / 1000.0,
            phase_deg=ph, cos_phase=float(math.cos(math.radians(ph))),
        ))

    groups = {"table_up": [], "table_down": [], "cos_zero": []}
    for p in points:
        c = p["cos_phase"]
        if c > 0:
            groups["table_up"].append(p)
        elif c < 0:
            groups["table_down"].append(p)
        else:
            groups["cos_zero"].append(p)
    for name, g in groups.items():
        for p in g:
            p["group"] = name

    fits = {}
    for name in ("table_up", "table_down"):
        g = groups[name]
        if len(g) < 3:
            fits[name] = dict(n=len(g))
            continue
        x = np.array([p["approach_real_m_s"] for p in g], float)
        y = np.array([p["e"] for p in g], float)
        fits[name] = ols(x, y)

    # --- рендер: две отдельные панели (up | down) в одной фигуре --------
    counts = {k: len(v) for k, v in groups.items()}
    style = {
        "table_up": dict(color="#c0442b", marker="^",
                         title="table_up: cos φ > 0 (стол вверх)",
                         label="cos φ > 0, стол вверх"),
        "table_down": dict(color="#2b5fc0", marker="v",
                           title="table_down: cos φ < 0 (стол вниз)",
                           label="cos φ < 0, стол вниз"),
    }
    # единые диапазоны осей для обеих панелей (по всем e<1 точкам)
    all_x = np.array([p["approach_real_m_s"] for p in points], float)
    all_y = np.array([p["e"] for p in points], float)
    x_pad = 0.04 * (all_x.max() - all_x.min() + 1e-9)
    xlim = (float(all_x.min() - x_pad), float(all_x.max() + x_pad))
    ylim = (0.0, 1.02)  # верх — чтобы горизонталь e = 1 была видна

    fig, axes = plt.subplots(1, 2, figsize=(14.0, 6.4), sharex=True, sharey=True)
    for ax, name in zip(axes, ("table_up", "table_down")):
        g = groups[name]
        st = style[name]
        x = np.array([p["approach_real_m_s"] for p in g], float)
        y = np.array([p["e"] for p in g], float)
        ax.scatter(x, y, s=40, color=st["color"], marker=st["marker"],
                   edgecolor="white", linewidth=0.4, alpha=0.9, zorder=3,
                   label=f"{st['label']}, n={len(g)}")

        f = fits[name]
        if f.get("n", 0) >= 3:
            xx = np.array([f["x_min"], f["x_max"]])
            ax.plot(xx, f["a"] * xx + f["b"], color=st["color"],
                    linewidth=2.2, zorder=5, label="МНК")
            # подпись в правом верхнем углу панели — не перекрывает точки
            ax.text(
                0.985, 0.965,
                f"e = {f['a']:.3f}·v + {f['b']:.3f}\n"
                f"r = {f['r']:.3f}\nR² = {f['r2']:.3f}\nn = {f['n']}",
                transform=ax.transAxes, ha="right", va="top", fontsize=9,
                color=st["color"], zorder=6,
                bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                          edgecolor=st["color"], alpha=0.92),
            )

        ax.axhline(1.0, color="#777777", linewidth=1.0,
                   linestyle=(0, (5, 3)), zorder=1, label="e = 1")
        ax.set_title(f"{st['title']}   (n = {len(g)})",
                     fontsize=11.5, loc="left")
        ax.set_xlabel("относительная скорость сближения, м/с (t_real, k=16)")
        ax.grid(True, color="#c9c9c9", linewidth=0.6, alpha=0.75)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlim(xlim)
        ax.set_ylim(ylim)
        ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=0.92)

    axes[0].set_ylabel("коэффициент восстановления e")

    fig.suptitle("e от относительной скорости сближения по направлению движения "
                 "стола (e < 1, отдельные МНК)", fontsize=13, x=0.01, ha="left")
    fig.text(
        0.012, 0.012,
        f"Источник: e_recalc_all/all_impacts.csv + cad/cos_phase_vs_impact.csv; "
        f"e<1: {len(points)} из {n_matched} matched "
        f"(up={counts['table_up']}, down={counts['table_down']}, "
        f"cos_zero={counts['cos_zero']}); e≥1 исключено: {n_e_ge_1}; "
        f"прямая — МНК на [x_min,x_max] группы; r — Пирсон.",
        fontsize=7.4, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.035, 1, 0.94))
    fig.savefig(FIG / "e_vs_vrel_table_dir.svg")
    fig.savefig(PIC / "e_vs_vrel_table_dir.png", dpi=170)
    plt.close(fig)

    # --- CSV ------------------------------------------------------------
    fields = ["video", "impact_id", "t_video", "e", "approach_video_mm_s",
              "approach_real_m_s", "phase_deg", "cos_phase", "group"]
    with open(HERE / "e_vs_vrel_table_dir.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in points:
            w.writerow({
                "video": p["video"], "impact_id": p["impact_id"],
                "t_video": p["t_video"],
                "e": f"{p['e']:.6f}",
                "approach_video_mm_s": f"{p['approach_video_mm_s']:.6f}",
                "approach_real_m_s": f"{p['approach_real_m_s']:.6f}",
                "phase_deg": f"{p['phase_deg']:.6f}",
                "cos_phase": f"{p['cos_phase']:.6f}",
                "group": p["group"],
            })

    # --- summary --------------------------------------------------------
    def clean(d: dict) -> dict:
        return {k: (round(v, 9) if isinstance(v, float) else v)
                for k, v in d.items()}

    summary = dict(
        source_e="e_recalc_all/all_impacts.csv",
        source_phase="cad/cos_phase_vs_impact.csv",
        match="(video, impact_id)",
        k=K,
        x="approach_real = approach_video * k / 1000, м/с",
        filter="e < 1",
        grouping="cos(phase_deg): >0 table_up, <0 table_down, =0 cos_zero",
        n_total=n_total,
        n_matched=n_matched,
        n_skipped=n_skipped,
        n_used_e_lt_1=len(points),
        n_excluded_e_ge_1=n_e_ge_1,
        check_used_plus_skipped=n_matched + n_skipped,
        counts=counts,
        groups={name: clean(fits[name]) for name in ("table_up", "table_down")},
        cos_zero_n=counts["cos_zero"],
        cos_zero_impact_ids=[p["impact_id"] for p in groups["cos_zero"]],
    )
    (HERE / "e_vs_vrel_table_dir_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"всего событий e: {n_total}; matched: {n_matched}; "
          f"skipped: {n_skipped}; e>=1: {n_e_ge_1}; e<1: {len(points)}")
    print(f"проверка used+skipped: {n_matched}+{n_skipped}={n_total}")
    print(f"counts: up={counts['table_up']}, down={counts['table_down']}, "
          f"cos_zero={counts['cos_zero']}")
    for name in ("table_up", "table_down"):
        f = fits[name]
        print(f"{name}: n={f.get('n')} a={f.get('a'):.6f} b={f.get('b'):.6f} "
              f"r={f.get('r'):.6f} R2={f.get('r2'):.6f}")


if __name__ == "__main__":
    main()
