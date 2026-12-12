#!/usr/bin/env python3
"""Диагностика: высотная фаза vs время-фаза и QC амплитуды."""
from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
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
IN = CAD / "all_points.csv"
DPI = 220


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


def load() -> list[dict]:
    with open(IN, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        out.append({
            "source": r["source"], "video": r["video"],
            "impact_id": r["impact_id"],
            "t_video": num(r["t_video"]),
            "phase_h": num(r["phase_deg"]),
            "phase_t": num(r["phase_time_deg"]),
            "dphase": num(r["dphase_deg"]),
            "one_t": int(num(r.get("one_t_main")) == 1),
            "used": int(num(r.get("used_main")) == 1),
            "exclude_reason": r.get("exclude_reason", ""),
            "qc_flags": r.get("qc_flags", ""),
            "A": num(r.get("A_mm")),
            "A_fit": num(r.get("A_fit_mm")),
            "A_med": num(r.get("A_med_video_mm")),
            "A_expected": num(r.get("A_expected_mm")),
            "A_ratio_median": num(r.get("A_ratio_median")),
            "A_ratio_expected": num(r.get("A_ratio_expected")),
            "A_ratio_fit": num(r.get("A_ratio_fit")),
            "cycle_id": r.get("cycle_id", ""),
            "T": num(r.get("T_video_s")),
        })
    return out


def phase_validation(rows: list[dict]) -> dict:
    used = [r for r in rows if r["used"] and math.isfinite(r["phase_h"])
            and math.isfinite(r["phase_t"])]
    d = np.array([r["dphase"] for r in used if math.isfinite(r["dphase"])], float)
    per_video = {}
    for v in sorted({r["video"] for r in used}):
        dv = np.array([r["dphase"] for r in used if r["video"] == v
                       and math.isfinite(r["dphase"])], float)
        if len(dv):
            per_video[v] = {
                "n": int(len(dv)),
                "median_abs_deg": float(np.median(np.abs(dv))),
                "p95_abs_deg": float(np.percentile(np.abs(dv), 95)),
                "frac_abs_lt_10": float(np.mean(np.abs(dv) < 10.0)),
            }

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=DPI,
                             gridspec_kw={"width_ratios": [1.05, 1.0]})
    ax = axes[0]
    used_all = [r for r in used if not r["one_t"]]
    used_1t = [r for r in used if r["one_t"]]
    ax.scatter([r["phase_t"] for r in used_all], [r["phase_h"] for r in used_all],
               s=10, color="#377eb8", alpha=0.35, label="все")
    ax.scatter([r["phase_t"] for r in used_1t], [r["phase_h"] for r in used_1t],
               s=24, color="#e66101", alpha=0.85, label="1T")
    ax.plot([0, 360], [0, 360], color="#555555", linewidth=1.0, label="φ_h = φ_t")
    ax.fill_between([0, 360], [-10, 350], [10, 370], color="#cccccc", alpha=0.25,
                    label="±10°")
    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_xticks(np.arange(0, 361, 60))
    ax.set_yticks(np.arange(0, 361, 60))
    ax.set_xlabel("φ_t, ° (фаза по времени)")
    ax.set_ylabel("φ_h, ° (фаза по высоте)")
    ax.set_title(f"Сверка фаз: N = {len(used)}", loc="left")
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.legend(fontsize=8, loc="upper left")
    ax.text(0.985, 0.02,
            f"медиана |Δφ| = {np.median(np.abs(d)):.2f}°\n"
            f"p95 |Δφ| = {np.percentile(np.abs(d), 95):.2f}°\n"
            f"|Δφ| < 10°: {np.mean(np.abs(d) < 10.0):.1%}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))

    ax = axes[1]
    signed = np.where(d < -180, d + 360, np.where(d > 180, d - 360, d))
    ax.hist(signed, bins=np.arange(-180, 181, 10), color="#4daf4a",
            edgecolor="white", linewidth=0.5)
    ax.axvline(0, color="#555555", linewidth=1.0)
    ax.set_xlabel("Δφ = φ_h − φ_t, °")
    ax.set_ylabel("количество точек")
    ax.set_title("Распределение расхождения фаз", loc="left")
    ax.grid(True, axis="y", color="#d8d8d8", linewidth=0.6)
    fig.suptitle("Высотная фаза против время-фазы (только used_main=1)",
                 fontsize=13, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "phase_height_vs_time.svg")
    fig.savefig(PIC / "phase_height_vs_time.png")
    plt.close(fig)

    summary = {
        "n_used_with_phase": len(used),
        "median_abs_dphase_deg": float(np.median(np.abs(d))) if len(d) else None,
        "p95_abs_dphase_deg": float(np.percentile(np.abs(d), 95)) if len(d) else None,
        "max_abs_dphase_deg": float(np.max(np.abs(d))) if len(d) else None,
        "frac_abs_lt_10": float(np.mean(np.abs(d) < 10.0)) if len(d) else None,
        "frac_abs_lt_20": float(np.mean(np.abs(d) < 20.0)) if len(d) else None,
        "per_video": per_video,
    }
    (CAD / "phase_validation_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    return summary


def amplitude_qc(rows: list[dict]) -> dict:
    # все строки, у которых есть A
    withA = [r for r in rows if math.isfinite(r["A"])]
    videos = sorted({r["video"] for r in withA},
                    key=lambda v: (v != "movie02", v))
    ncol, nrow = 4, 4
    fig, axes = plt.subplots(nrow, ncol, figsize=(18.0, 12.0), dpi=DPI,
                             sharex=False, sharey=True)
    axes = axes.ravel()
    for ax, v in zip(axes, videos):
        vr = [r for r in withA if r["video"] == v]
        vr.sort(key=lambda r: r["t_video"])
        used = [r for r in vr if r["used"]]
        bad = [r for r in vr if not r["used"]]
        ax.scatter([r["t_video"] for r in used], [r["A"] for r in used],
                   s=10, color="#377eb8", alpha=0.65, label="used")
        ax.scatter([r["t_video"] for r in bad], [r["A"] for r in bad],
                   s=26, marker="x", color="#d62728", linewidth=0.8,
                   label="исключено")
        Amed = next((r["A_med"] for r in vr if math.isfinite(r["A_med"])), float("nan"))
        Aexp = next((r["A_expected"] for r in vr if math.isfinite(r["A_expected"])), float("nan"))
        if math.isfinite(Amed):
            ax.axhline(Amed, color="#2ca02c", linewidth=1.1, linestyle="-",
                       label=f"A_med={Amed:.2f}")
        if math.isfinite(Aexp):
            ax.axhline(Aexp, color="#ff7f0e", linewidth=1.1, linestyle="--",
                       label=f"A_expected={Aexp:.2f}")
        ax.set_yscale("log")
        ax.set_title(v, fontsize=9, loc="left")
        ax.grid(True, which="both", color="#e0e0e0", linewidth=0.5)
        ax.tick_params(axis="both", labelsize=7)
        if v == "movie02":
            ax.legend(fontsize=5.5, loc="upper right")
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[::ncol]:
        ax.set_ylabel("A, мм (log)", fontsize=8)
    for ax in axes[-ncol:]:
        ax.set_xlabel("t видео, с", fontsize=8)
    fig.suptitle("QC амплитуды: A=(max−min)/2 по циклам, исключённые точки красным",
                 fontsize=13, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(FIG / "amplitude_qc.svg")
    fig.savefig(PIC / "amplitude_qc.png")
    plt.close(fig)

    reasons = Counter(r["exclude_reason"] for r in rows if not r["used"])
    by_video = {}
    for v in videos:
        vr = [r for r in rows if r["video"] == v]
        by_video[v] = {
            "n": len(vr),
            "n_used": sum(r["used"] for r in vr),
            "n_excluded": sum(1 for r in vr if not r["used"]),
            "A_med": next((r["A_med"] for r in vr if math.isfinite(r["A_med"])), None),
            "A_expected": next((r["A_expected"] for r in vr if math.isfinite(r["A_expected"])), None),
        }

    # топ выбросов по |log10(ratio)|, только исключённые
    def score(r):
        vals = []
        for x in (r["A_ratio_median"], r["A_ratio_expected"], r["A_ratio_fit"]):
            if math.isfinite(x) and x > 0:
                vals.append(abs(math.log10(x)))
        return max(vals) if vals else -1.0

    bad = sorted((r for r in rows if not r["used"]), key=score, reverse=True)[:20]
    top = []
    for r in bad:
        top.append({
            "video": r["video"], "impact_id": r["impact_id"],
            "t_video": r["t_video"], "A_mm": r["A"],
            "A_fit_mm": r["A_fit"],
            "A_med_mm": r["A_med"], "A_expected_mm": r["A_expected"],
            "A_ratio_median": r["A_ratio_median"],
            "A_ratio_expected": r["A_ratio_expected"],
            "A_ratio_fit": r["A_ratio_fit"],
            "exclude_reason": r["exclude_reason"],
            "qc_flags": r["qc_flags"],
            "cycle_id": r["cycle_id"],
        })
    summary = {
        "n_rows_with_A": len(withA),
        "exclude_reasons": dict(reasons),
        "by_video": by_video,
        "top_excluded": top,
    }
    (CAD / "amplitude_qc_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    return summary


def main() -> None:
    rows = load()
    pv = phase_validation(rows)
    aq = amplitude_qc(rows)
    for p in [FIG / "phase_height_vs_time.svg", FIG / "amplitude_qc.svg",
              CAD / "phase_validation_summary.json",
              CAD / "amplitude_qc_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("phase validation:", json.dumps(
        {k: v for k, v in pv.items() if k != "per_video"}, indent=1,
        ensure_ascii=False))
    print("amplitude reasons:", json.dumps(aq["exclude_reasons"], indent=1,
                                          ensure_ascii=False))


if __name__ == "__main__":
    main()
