#!/usr/bin/env python3
"""e(v_rel) для новых высотных phi: cos φ > 0 и cos φ < 0.

Источник e (только чтение):
  stages/movie05/e_recalc_all/all_impacts.csv
Источник новой фазы:
  stages/movie06/cad/all_points.csv

Сопоставление по (video, impact_id). Берутся только used_main=1,
e < 1 (как в movie05/1D), конечные cos φ и approach_video.
x = approach_real = approach_video * 16 / 1000, м/с
y = e
Группы: cos φ > 0 (стол вверх), cos φ < 0 (стол вниз), cos φ = 0.
Для каждой группы — МНК e = a*x + b, Pearson r, R², n.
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
STAGES = STAGE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
SRC_E = STAGES / "movie05" / "e_recalc_all" / "all_impacts.csv"
SRC_POINTS = CAD / "all_points.csv"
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
    if len(x) < 3 or np.std(x) == 0 or np.std(y) == 0:
        return {"n": int(len(x)), "a": None, "b": None, "r": None,
                "R2": None, "x_min": None, "x_max": None,
                "resid_std": None, "y_min": None, "y_max": None}
    a, b = (float(v) for v in np.polyfit(x, y, 1))
    pred = a * x + b
    r = float(np.corrcoef(x, y)[0, 1])
    return {
        "n": int(len(x)), "a": a, "b": b, "r": r, "R2": float(r * r),
        "x_min": float(np.min(x)), "x_max": float(np.max(x)),
        "resid_std": float(np.std(y - pred, ddof=1)),
        "y_min": float(np.min(y)), "y_max": float(np.max(y)),
    }


def load_points() -> dict[tuple[str, str], dict]:
    rows = read_csv(SRC_POINTS)
    return {(r["video"], r["impact_id"]): r for r in rows}


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    points = load_points()
    e_rows = read_csv(SRC_E)

    matched = 0
    skipped_missing = 0
    skipped_qc = 0
    e_ge_1 = 0
    neg_e = 0
    data = []
    for r in e_rows:
        video = r.get("video", "")
        impact_id = str(r.get("id", "")).strip()
        p = points.get((video, impact_id))
        if p is None:
            skipped_missing += 1
            continue
        matched += 1
        if (p.get("used_main", "").strip() != "1"
                or p.get("phase_deg", "") == ""
                or p.get("cos_phi", "") == ""):
            skipped_qc += 1
            continue
        e = num(r.get("e"))
        av = num(r.get("approach_video"))
        c = num(p.get("cos_phi"))
        ph = num(p.get("phase_deg"))
        if not (math.isfinite(e) and math.isfinite(av) and math.isfinite(c)
                and math.isfinite(ph)):
            skipped_qc += 1
            continue
        if e >= 1.0:
            e_ge_1 += 1
            continue
        if e < 0:
            neg_e += 1
        vrel = av * K / 1000.0
        if c > 0:
            group = "up"
        elif c < 0:
            group = "down"
        else:
            group = "zero"
        phase_signed = (ph + 180.0) % 360.0 - 180.0
        if phase_signed > 0:
            group_phi = "phi_pos"
        elif phase_signed < 0:
            group_phi = "phi_neg"
        else:
            group_phi = "phi_zero"
        data.append({
            "video": video,
            "impact_id": impact_id,
            "t_video": num(p.get("t_video")),
            "e": e,
            "approach_video_mm_s": av,
            "v_rel_m_s": vrel,
            "phase_deg": ph,
            "phase_signed": phase_signed,
            "cos_phi": c,
            "group": group,
            "group_phi": group_phi,
            "one_t_main": p.get("one_t_main", ""),
            "A_mm": num(p.get("A_mm")),
        })

    groups = {g: [p for p in data if p["group"] == g] for g in ("up", "down", "zero")}
    fits = {}
    for g in ("up", "down"):
        pts = groups[g]
        x = np.array([p["v_rel_m_s"] for p in pts], float)
        y = np.array([p["e"] for p in pts], float)
        fits[g] = ols(x, y)

    # Разбиение по знаку знаковой фазы:
    # phase_signed = ((phi + 180) mod 360) - 180.
    groups_phi = {g: [p for p in data if p["group_phi"] == g]
                  for g in ("phi_pos", "phi_neg", "phi_zero")}
    fits_phi = {}
    for g in ("phi_pos", "phi_neg"):
        pts = groups_phi[g]
        x = np.array([p["v_rel_m_s"] for p in pts], float)
        y = np.array([p["e"] for p in pts], float)
        fits_phi[g] = ols(x, y)

    # --- график: две панели с общими осями ---
    all_v = np.array([p["v_rel_m_s"] for p in data], float)
    pad = 0.04 * (float(np.max(all_v) - np.min(all_v)) + 1e-9)
    xlim = (float(np.min(all_v) - pad), float(np.max(all_v) + pad))
    style = {
        "up": dict(color="#c0442b", marker="^", title="cos φ > 0 (стол вверх)",
                   label="cos φ > 0"),
        "down": dict(color="#2b5fc0", marker="v", title="cos φ < 0 (стол вниз)",
                     label="cos φ < 0"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 6.2), dpi=220,
                             sharex=True, sharey=True)
    for ax, g in zip(axes, ("up", "down")):
        pts = groups[g]
        st = style[g]
        ax.scatter([p["v_rel_m_s"] for p in pts], [p["e"] for p in pts],
                   s=40, color=st["color"], marker=st["marker"],
                   edgecolor="white", linewidth=0.4, alpha=0.9, zorder=3,
                   label=f"{st['label']}, n={len(pts)}")
        f = fits[g]
        if f["n"] >= 3:
            xx = np.array([f["x_min"], f["x_max"]])
            ax.plot(xx, f["a"] * xx + f["b"], color=st["color"],
                    linewidth=2.2, zorder=5, label="МНК")
            ax.text(0.985, 0.965,
                    f"e = {f['a']:.3f}·v + {f['b']:.3f}\n"
                    f"r = {f['r']:.3f}\nR² = {f['R2']:.3f}\nn = {f['n']}",
                    transform=ax.transAxes, ha="right", va="top", fontsize=9,
                    color=st["color"], zorder=6,
                    bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                              edgecolor=st["color"], alpha=0.92))
        ax.axhline(1.0, color="#777777", linewidth=1.0,
                   linestyle=(0, (5, 3)), zorder=1, label="e = 1")
        ax.set_title(f"{st['title']}   (n = {len(pts)})", fontsize=11.5,
                     loc="left")
        ax.set_xlabel("v_rel = v_table − v_ball_pre, м/с (t_real, k=16)")
        ax.grid(True, color="#c9c9c9", linewidth=0.6, alpha=0.75)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlim(*xlim)
        ax.set_ylim(0.0, 1.02)
        ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=0.92)
    axes[0].set_ylabel("коэффициент восстановления e")
    fig.suptitle("e от относительной скорости для новых высотных φ "
                 "(e < 1, отдельные МНК)", fontsize=13, x=0.01, ha="left")
    fig.text(0.012, 0.012,
             f"Источники: movie05/e_recalc_all/all_impacts.csv + "
             f"movie06/cad/all_points.csv; matched={matched}, "
             f"QC-skipped={skipped_qc}, e≥1={e_ge_1}, e<1={len(data)}; "
             f"up={len(groups['up'])}, down={len(groups['down'])}, "
             f"cos=0={len(groups['zero'])}; K=16.",
             fontsize=7.4, color="#444444")
    fig.tight_layout(rect=(0, 0.035, 1, 0.94))
    fig.savefig(FIG / "e_vs_vrel_newphi.svg")
    fig.savefig(PIC / "e_vs_vrel_newphi.png")
    plt.close(fig)

    # --- график по знаку фазы φ: pos / neg ---
    style_phi = {
        "phi_pos": dict(color="#7b3294", marker="o",
                        title="φ > 0 (знаковая фаза)", label="φ > 0"),
        "phi_neg": dict(color="#008837", marker="s",
                        title="φ < 0 (знаковая фаза)", label="φ < 0"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 6.2), dpi=220,
                             sharex=True, sharey=True)
    for ax, g in zip(axes, ("phi_pos", "phi_neg")):
        pts = groups_phi[g]
        st = style_phi[g]
        ax.scatter([p["v_rel_m_s"] for p in pts], [p["e"] for p in pts],
                   s=40, color=st["color"], marker=st["marker"],
                   edgecolor="white", linewidth=0.4, alpha=0.9, zorder=3,
                   label=f"{st['label']}, n={len(pts)}")
        f = fits_phi[g]
        if f["n"] >= 3:
            xx = np.array([f["x_min"], f["x_max"]])
            ax.plot(xx, f["a"] * xx + f["b"], color=st["color"],
                    linewidth=2.2, zorder=5, label="МНК")
            ax.text(0.985, 0.965,
                    f"e = {f['a']:.3f}·v + {f['b']:.3f}\n"
                    f"r = {f['r']:.3f}\nR² = {f['R2']:.3f}\nn = {f['n']}",
                    transform=ax.transAxes, ha="right", va="top", fontsize=9,
                    color=st["color"], zorder=6,
                    bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                              edgecolor=st["color"], alpha=0.92))
        ax.axhline(1.0, color="#777777", linewidth=1.0,
                   linestyle=(0, (5, 3)), zorder=1, label="e = 1")
        ax.set_title(f"{st['title']}   (n = {len(pts)})", fontsize=11.5,
                     loc="left")
        ax.set_xlabel("v_rel = v_table − v_ball_pre, м/с (t_real, k=16)")
        ax.grid(True, color="#c9c9c9", linewidth=0.6, alpha=0.75)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlim(*xlim)
        ax.set_ylim(0.0, 1.02)
        ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=0.92)
    axes[0].set_ylabel("коэффициент восстановления e")
    fig.suptitle("e от относительной скорости для новых φ: знак φ "
                 "(e < 1, отдельные МНК)", fontsize=13, x=0.01, ha="left")
    fig.text(0.012, 0.012,
             f"phase_signed = ((φ+180) mod 360) − 180; "
             f"φ>0: {len(groups_phi['phi_pos'])}, "
             f"φ<0: {len(groups_phi['phi_neg'])}, "
             f"φ=0: {len(groups_phi['phi_zero'])}; "
             f"e<1: {len(data)}; K=16.",
             fontsize=7.4, color="#444444")
    fig.tight_layout(rect=(0, 0.035, 1, 0.94))
    fig.savefig(FIG / "e_vs_vrel_phi_sign.svg")
    fig.savefig(PIC / "e_vs_vrel_phi_sign.png")
    plt.close(fig)

    # --- CSV ---
    fields = ["video", "impact_id", "t_video", "e",
              "approach_video_mm_s", "v_rel_m_s", "phase_deg", "phase_signed",
              "cos_phi", "group", "group_phi", "one_t_main", "A_mm"]
    with open(CAD / "e_vs_vrel_newphi.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in data:
            w.writerow({k: (f"{p[k]:.6f}" if isinstance(p[k], float) else p[k])
                        for k in fields})

    fields_phi = ["video", "impact_id", "t_video", "e",
                  "approach_video_mm_s", "v_rel_m_s", "phase_deg",
                  "phase_signed", "cos_phi", "group_phi", "one_t_main", "A_mm"]
    with open(CAD / "e_vs_vrel_phi_sign.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields_phi)
        w.writeheader()
        for p in data:
            w.writerow({k: (f"{p[k]:.6f}" if isinstance(p[k], float) else p[k])
                        for k in fields_phi})

    summary = {
        "source_e": "stages/movie05/e_recalc_all/all_impacts.csv",
        "source_phase": "stages/movie06/cad/all_points.csv",
        "match": "(video, impact_id)",
        "k": K,
        "x": "v_rel = approach_video * k / 1000, м/с",
        "filter": "used_main=1, e < 1, finite phase/cos",
        "grouping": "cos_phi > 0 -> up, < 0 -> down, = 0 -> zero",
        "counts": {
            "e_rows_total": len(e_rows),
            "matched": matched,
            "skipped_missing": skipped_missing,
            "skipped_qc": skipped_qc,
            "excluded_e_ge_1": e_ge_1,
            "negative_e": neg_e,
            "used_e_lt_1": len(data),
            "up": len(groups["up"]),
            "down": len(groups["down"]),
            "cos_zero": len(groups["zero"]),
        },
        "fits": fits,
        "phi_sign": {
            "definition": "phase_signed = ((phase_deg + 180) mod 360) - 180",
            "counts": {
                "phi_pos": len(groups_phi["phi_pos"]),
                "phi_neg": len(groups_phi["phi_neg"]),
                "phi_zero": len(groups_phi["phi_zero"]),
            },
            "fits": fits_phi,
        },
        "checks": {
            "matched_plus_missing_equals_total": matched + skipped_missing == len(e_rows),
            "used_plus_e_ge_1_plus_qc": len(data) + e_ge_1 + skipped_qc == matched,
            "up_plus_down_plus_zero": len(groups["up"]) + len(groups["down"])
            + len(groups["zero"]) == len(data),
            "phi_pos_plus_neg_plus_zero": len(groups_phi["phi_pos"])
            + len(groups_phi["phi_neg"]) + len(groups_phi["phi_zero"]) == len(data),
            "e_lt_1_all": all(p["e"] < 1.0 for p in data),
        },
    }
    (CAD / "e_vs_vrel_newphi_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    phi_summary = {
        "source_e": summary["source_e"],
        "source_phase": summary["source_phase"],
        "match": summary["match"],
        "k": K,
        "x": summary["x"],
        "filter": summary["filter"],
        "phase_signed": "((phase_deg + 180) mod 360) - 180",
        "grouping": "phase_signed > 0 -> phi_pos, < 0 -> phi_neg, = 0 -> phi_zero",
        "counts": summary["phi_sign"]["counts"],
        "fits": fits_phi,
        "checks": {
            "phi_pos_plus_neg_plus_zero": len(groups_phi["phi_pos"])
            + len(groups_phi["phi_neg"]) + len(groups_phi["phi_zero"]) == len(data),
            "e_lt_1_all": all(p["e"] < 1.0 for p in data),
        },
    }
    (CAD / "e_vs_vrel_phi_sign_summary.json").write_text(
        json.dumps(phi_summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "e_vs_vrel_newphi.svg", PIC / "e_vs_vrel_newphi.png",
              FIG / "e_vs_vrel_phi_sign.svg", PIC / "e_vs_vrel_phi_sign.png",
              CAD / "e_vs_vrel_newphi.csv",
              CAD / "e_vs_vrel_phi_sign.csv",
              CAD / "e_vs_vrel_newphi_summary.json",
              CAD / "e_vs_vrel_phi_sign_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
