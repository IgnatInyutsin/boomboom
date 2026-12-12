#!/usr/bin/env python3
"""Карта режимов по dt/T: 0.25, 0.5, 1, 2, 4 (both sides).

ratio = dt / T_avg, T = 16/f (видео-период стола).
Для внутреннего удара:
  r_left  = (t[i] - t[i-1]) / T_left
  r_right = (t[i+1] - t[i]) / T_right
both_q = |r_left/q - 1| <= tol и |r_right/q - 1| <= tol.

Вход: cad/all_points.csv (used_main=1, movie04).
Выход:
  cad/mode_map_impacts.csv
  cad/mode_map_intervals.csv
  cad/mode_map_summary.json
  fig/hist_dt_over_T.svg
  fig/mode_map_both_sides.svg
  fig/mode_map_2d.svg
  fig/mode_map_by_video.svg
  pic/*.png
"""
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
TARGETS = (0.25, 0.5, 1.0, 2.0, 4.0)
TOL_MAIN = 0.10
TOL_STRICT = 0.05
F_MIN, F_MAX = 0.0, 5.0
F_BIN = 0.05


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
        if r.get("source") != "movie04":
            continue
        if r.get("used_main", "").strip() != "1":
            continue
        t = num(r.get("t_video"))
        T = num(r.get("T_video_s"))
        if not (math.isfinite(t) and math.isfinite(T) and T > 0):
            continue
        out.append({
            "video": r["video"],
            "impact_id": r["impact_id"],
            "t": t,
            "T": T,
            "phase": num(r.get("phase_deg")),
            "cos": num(r.get("cos_phi")),
        })
    return out


def build(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    by_video = defaultdict(list)
    for r in rows:
        by_video[r["video"]].append(r)
    impacts: list[dict] = []
    intervals: list[dict] = []
    for video in sorted(by_video, key=lambda v: int(v[5:])):
        rs = sorted(by_video[video], key=lambda r: r["t"])
        for r in rs:
            r["r_left"] = float("nan")
            r["r_right"] = float("nan")
            r["i_left"] = None
            r["i_right"] = None
        for i in range(len(rs) - 1):
            a, b = rs[i], rs[i + 1]
            dt = b["t"] - a["t"]
            Tavg = 0.5 * (a["T"] + b["T"])
            ratio = dt / Tavg if Tavg > 0 else float("nan")
            intervals.append({
                "video": video,
                "i": i,
                "impact_id_a": a["impact_id"],
                "impact_id_b": b["impact_id"],
                "t_a": a["t"],
                "t_b": b["t"],
                "dt": dt,
                "T_a": a["T"],
                "T_b": b["T"],
                "T_avg": Tavg,
                "ratio": ratio,
            })
            a["r_right"] = ratio
            a["i_right"] = i
            b["r_left"] = ratio
            b["i_left"] = i
        for i, r in enumerate(rs):
            r["index"] = i
            r["n_video"] = len(rs)
            for q in TARGETS:
                tag = f"{q:g}"
                for tol, label in ((TOL_MAIN, "10"), (TOL_STRICT, "05")):
                    left = (math.isfinite(r["r_left"])
                            and abs(r["r_left"] / q - 1.0) <= tol)
                    right = (math.isfinite(r["r_right"])
                             and abs(r["r_right"] / q - 1.0) <= tol)
                    r[f"left_{tag}_{label}"] = int(left)
                    r[f"right_{tag}_{label}"] = int(right)
                    r[f"both_{tag}_{label}"] = int(left and right)
            impacts.append(r)
    return impacts, intervals


def hist_figure(intervals: list[dict]) -> None:
    ratios = np.array([x["ratio"] for x in intervals
                       if math.isfinite(x["ratio"])], float)
    inside = ratios[(ratios >= F_MIN) & (ratios <= F_MAX)]
    over = int(np.sum(ratios > F_MAX))
    bins = np.arange(F_MIN, F_MAX + F_BIN * 0.5, F_BIN)
    fig, ax = plt.subplots(figsize=(12.0, 6.0), dpi=DPI)
    ax.hist(inside, bins=bins, color="#4c72b0", edgecolor="white",
            linewidth=0.4, alpha=0.9, label=f"интервалы, n={len(inside)}")
    counts10 = []
    counts05 = []
    for q in TARGETS:
        ax.axvline(q, color="#b2182b", linewidth=1.2, linestyle="--",
                   zorder=4)
        c10 = int(np.sum(np.abs(ratios / q - 1.0) <= TOL_MAIN))
        c05 = int(np.sum(np.abs(ratios / q - 1.0) <= TOL_STRICT))
        counts10.append(c10)
        counts05.append(c05)
        ax.text(q, ax.get_ylim()[1] * 0.96,
                f"{q:g}T\n±10%: {c10}\n±5%: {c05}",
                ha="center", va="top", fontsize=7.2,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white",
                          edgecolor="#cccccc", alpha=0.85))
    ax.set_xlim(F_MIN, F_MAX)
    ax.set_xlabel("ratio = Δt / T_avg (число периодов стола между ударами)")
    ax.set_ylabel("количество интервалов")
    ax.set_title("Гистограмма Δt/T; линии 0.25, 0.5, 1, 2, 4", loc="left")
    ax.grid(True, axis="y", color="#d8d8d8", linewidth=0.6)
    ax.legend(loc="upper right", fontsize=8)
    if over:
        ax.text(0.99, 0.55, f"ratio > {F_MAX:g}: {over} инт. (не показаны)",
                transform=ax.transAxes, ha="right", va="center", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#fff3cd",
                          edgecolor="#e0b000", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / "hist_dt_over_T.svg")
    fig.savefig(PIC / "hist_dt_over_T.png")
    plt.close(fig)


def bars_figure(impacts: list[dict]) -> None:
    x = np.arange(len(TARGETS))
    both10 = [sum(r[f"both_{q:g}_10"] for r in impacts) for q in TARGETS]
    both05 = [sum(r[f"both_{q:g}_05"] for r in impacts) for q in TARGETS]
    one10 = [sum(max(r[f"left_{q:g}_10"], r[f"right_{q:g}_10"])
                 for r in impacts) for q in TARGETS]
    fig, ax = plt.subplots(figsize=(10.5, 6.0), dpi=DPI)
    w = 0.26
    ax.bar(x - w, both10, width=w, color="#b2182b", label="both sides, ±10 %")
    ax.bar(x, both05, width=w, color="#e08214", label="both sides, ±5 %")
    ax.bar(x + w, one10, width=w, color="#9ecae1", label="хотя бы одна сторона, ±10 %")
    for i, (b10, b05, o10) in enumerate(zip(both10, both05, one10)):
        ax.text(i - w, b10 + 0.3, str(b10), ha="center", va="bottom", fontsize=8)
        ax.text(i, b05 + 0.3, str(b05), ha="center", va="bottom", fontsize=8)
        ax.text(i + w, o10 + 0.3, str(o10), ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{q:g}T" for q in TARGETS])
    ax.set_xlabel("целевой режим q = Δt/T")
    ax.set_ylabel("количество ударов")
    ax.set_title("Карта режимов: удары с обоими соседними интервалами около qT",
                 loc="left")
    ax.grid(True, axis="y", color="#d8d8d8", linewidth=0.6)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_both_sides.svg")
    fig.savefig(PIC / "mode_map_both_sides.png")
    plt.close(fig)


def map2d_figure(impacts: list[dict]) -> None:
    pts = [(r["r_left"], r["r_right"]) for r in impacts
           if math.isfinite(r["r_left"]) and math.isfinite(r["r_right"])]
    x = np.array([p[0] for p in pts], float)
    y = np.array([p[1] for p in pts], float)
    lo, hi = -2.5, 3.5  # log2: 0.177 .. 11.3
    step = 0.25
    edges = np.arange(lo, hi + step * 0.5, step)
    lx = np.log2(x)
    ly = np.log2(y)
    m = ((lx >= lo) & (lx <= hi) & (ly >= lo) & (ly <= hi))
    h, _, _ = np.histogram2d(lx[m], ly[m], bins=(edges, edges))
    out = int(np.sum(~m))
    fig, ax = plt.subplots(figsize=(10.0, 8.0), dpi=DPI)
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    masked = np.ma.masked_where(h.T == 0, h.T)
    im = ax.imshow(masked, origin="lower", aspect="auto",
                   extent=[lo, hi, lo, hi], cmap=cmap,
                   vmin=0, vmax=max(int(h.max()), 1),
                   interpolation="nearest")
    ticks = [0.25, 0.5, 1, 2, 4]
    ax.set_xticks(np.log2(ticks), labels=[f"{t:g}" for t in ticks])
    ax.set_yticks(np.log2(ticks), labels=[f"{t:g}" for t in ticks])
    ax.set_xlabel("r_left = Δt_left / T_left")
    ax.set_ylabel("r_right = Δt_right / T_right")
    ax.set_title("Карта режимов: r_left × r_right (both sides); цвет — число ударов",
                 loc="left", fontsize=11)
    for q in ticks:
        ax.axvline(np.log2(q), color="#2166ac", linewidth=0.8,
                   linestyle=":", alpha=0.8)
        ax.axhline(np.log2(q), color="#2166ac", linewidth=0.8,
                   linestyle=":", alpha=0.8)
    ax.plot([lo, hi], [lo, hi], color="#333333", linewidth=1.0,
            linestyle="--", alpha=0.8)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("количество ударов", fontsize=9)
    if out:
        ax.text(0.99, 0.02, f"вне диапазона 0.18…11: {out}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#fff3cd",
                          edgecolor="#e0b000", alpha=0.9))
    ax.text(0.01, 0.99, "диагональ — устойчивый режим qT–qT;\n"
                       "вне диагонали — переходы q1T–q2T",
            transform=ax.transAxes, ha="left", va="top", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_2d.svg")
    fig.savefig(PIC / "mode_map_2d.png")
    plt.close(fig)


def map2d_linear_figure(impacts: list[dict]) -> None:
    """Та же карта r_left × r_right, но в линейном масштабе 0…5."""
    pts = [(r["r_left"], r["r_right"]) for r in impacts
           if math.isfinite(r["r_left"]) and math.isfinite(r["r_right"])]
    x = np.array([p[0] for p in pts], float)
    y = np.array([p[1] for p in pts], float)
    lo, hi = 0.0, 5.0
    m = (x >= lo) & (x <= hi) & (y >= lo) & (y <= hi)
    out = int(np.sum(~m))
    bins = np.arange(lo, hi + 0.05, 0.1)
    h, _, _ = np.histogram2d(x[m], y[m], bins=(bins, bins))
    fig, ax = plt.subplots(figsize=(10.0, 8.0), dpi=DPI)
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    masked = np.ma.masked_where(h.T == 0, h.T)
    im = ax.imshow(masked, origin="lower", aspect="auto",
                   extent=[lo, hi, lo, hi], cmap=cmap,
                   vmin=0, vmax=max(int(h.max()), 1),
                   interpolation="nearest")
    ticks = [0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
    ax.set_xticks(ticks, labels=[f"{t:g}" for t in ticks])
    ax.set_yticks(ticks, labels=[f"{t:g}" for t in ticks])
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("r_left = Δt_left / T_left")
    ax.set_ylabel("r_right = Δt_right / T_right")
    ax.set_title("Карта режимов: r_left × r_right, линейный масштаб; цвет — число ударов",
                 loc="left", fontsize=11)
    for q in (0.25, 0.5, 1.0, 2.0, 4.0):
        ax.axvline(q, color="#2166ac", linewidth=0.8,
                   linestyle=":", alpha=0.8)
        ax.axhline(q, color="#2166ac", linewidth=0.8,
                   linestyle=":", alpha=0.8)
    ax.plot([lo, hi], [lo, hi], color="#333333", linewidth=1.0,
            linestyle="--", alpha=0.8)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("количество ударов", fontsize=9)
    if out:
        ax.text(0.99, 0.02, f"вне диапазона 0…5: {out}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#fff3cd",
                          edgecolor="#e0b000", alpha=0.9))
    ax.text(0.01, 0.99, "диагональ — устойчивый режим qT–qT;\n"
                       "вне диагонали — переходы q1T–q2T",
            transform=ax.transAxes, ha="left", va="top", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.9))
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_2d_linear.svg")
    fig.savefig(PIC / "mode_map_2d_linear.png")
    plt.close(fig)


def by_video_figure(impacts: list[dict]) -> None:
    videos = sorted({r["video"] for r in impacts}, key=lambda v: int(v[5:]))
    mat = np.zeros((len(videos), len(TARGETS)), int)
    for i, v in enumerate(videos):
        for j, q in enumerate(TARGETS):
            mat[i, j] = sum(r[f"both_{q:g}_10"] for r in impacts
                            if r["video"] == v)
    fig, ax = plt.subplots(figsize=(9.0, 8.0), dpi=DPI)
    cmap = plt.cm.YlOrRd.copy()
    cmap.set_bad("white")
    masked = np.ma.masked_where(mat == 0, mat)
    im = ax.imshow(masked, origin="upper", aspect="auto", cmap=cmap,
                   vmin=0, vmax=max(int(mat.max()), 1))
    ax.set_xticks(np.arange(len(TARGETS)),
                  labels=[f"{q:g}T" for q in TARGETS])
    ax.set_yticks(np.arange(len(videos)), labels=videos)
    for i in range(len(videos)):
        for j in range(len(TARGETS)):
            ax.text(j, i, str(mat[i, j]), ha="center", va="center",
                    fontsize=8, color="black")
    ax.set_xlabel("режим qT")
    ax.set_ylabel("видео")
    ax.set_title("both sides ±10 %: сколько ударов каждого режима по видео",
                 loc="left")
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("количество ударов", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "mode_map_by_video.svg")
    fig.savefig(PIC / "mode_map_by_video.png")
    plt.close(fig)


def main() -> None:
    rows = load()
    impacts, intervals = build(rows)
    hist_figure(intervals)
    bars_figure(impacts)
    map2d_figure(impacts)
    map2d_linear_figure(impacts)
    by_video_figure(impacts)

    # impacts CSV
    fields = ["video", "impact_id", "index", "n_video", "t_video", "phase_deg",
              "cos_phi", "r_left", "r_right"]
    for q in TARGETS:
        fields += [f"left_{q:g}_10", f"right_{q:g}_10", f"both_{q:g}_10",
                   f"left_{q:g}_05", f"right_{q:g}_05", f"both_{q:g}_05"]
    with open(CAD / "mode_map_impacts.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in impacts:
            out = {
                "video": r["video"], "impact_id": r["impact_id"],
                "index": r["index"], "n_video": r["n_video"],
                "t_video": f"{r['t']:.6f}",
                "phase_deg": f"{r['phase']:.6f}" if math.isfinite(r["phase"]) else "",
                "cos_phi": f"{r['cos']:.6f}" if math.isfinite(r["cos"]) else "",
                "r_left": f"{r['r_left']:.6f}" if math.isfinite(r["r_left"]) else "",
                "r_right": f"{r['r_right']:.6f}" if math.isfinite(r["r_right"]) else "",
            }
            for q in TARGETS:
                for k in (f"left_{q:g}_10", f"right_{q:g}_10", f"both_{q:g}_10",
                          f"left_{q:g}_05", f"right_{q:g}_05", f"both_{q:g}_05"):
                    out[k] = r[k]
            w.writerow(out)

    # intervals CSV
    with open(CAD / "mode_map_intervals.csv", "w", newline="", encoding="utf-8") as fh:
        fields_i = ["video", "i", "impact_id_a", "impact_id_b", "t_a", "t_b",
                    "dt", "T_a", "T_b", "T_avg", "ratio"]
        w = csv.DictWriter(fh, fieldnames=fields_i)
        w.writeheader()
        for r in intervals:
            w.writerow({
                "video": r["video"], "i": r["i"],
                "impact_id_a": r["impact_id_a"], "impact_id_b": r["impact_id_b"],
                "t_a": f"{r['t_a']:.6f}", "t_b": f"{r['t_b']:.6f}",
                "dt": f"{r['dt']:.6f}", "T_a": f"{r['T_a']:.6f}",
                "T_b": f"{r['T_b']:.6f}", "T_avg": f"{r['T_avg']:.6f}",
                "ratio": f"{r['ratio']:.6f}" if math.isfinite(r["ratio"]) else "",
            })

    ratios = np.array([r["ratio"] for r in intervals
                       if math.isfinite(r["ratio"])], float)
    both10 = {f"{q:g}": sum(r[f"both_{q:g}_10"] for r in impacts) for q in TARGETS}
    both05 = {f"{q:g}": sum(r[f"both_{q:g}_05"] for r in impacts) for q in TARGETS}
    one10 = {f"{q:g}": sum(max(r[f"left_{q:g}_10"], r[f"right_{q:g}_10"])
                           for r in impacts) for q in TARGETS}
    per_video = {}
    for v in sorted({r["video"] for r in impacts}, key=lambda v: int(v[5:])):
        vr = [r for r in impacts if r["video"] == v]
        per_video[v] = {
            "n_impacts": len(vr),
            "both_10": {f"{q:g}": sum(r[f"both_{q:g}_10"] for r in vr)
                        for q in TARGETS},
            "both_05": {f"{q:g}": sum(r[f"both_{q:g}_05"] for r in vr)
                        for q in TARGETS},
        }
    summary = {
        "source": "stages/movie06/cad/all_points.csv",
        "selection": "source=movie04, used_main=1",
        "ratio": "dt / T_avg; T=16/f=T_video; T_avg=0.5*(T_a+T_b)",
        "targets": list(TARGETS),
        "tolerance": {"main": TOL_MAIN, "strict": TOL_STRICT},
        "counts": {
            "impacts_total": len(impacts),
            "intervals_total": len(intervals),
            "ratio_finite": int(np.sum(np.isfinite(ratios))),
            "ratio_gt_5": int(np.sum(ratios > 5.0)),
            "ratio_median": float(np.median(ratios)),
            "both_10": both10,
            "both_05": both05,
            "one_side_10": one10,
        },
        "per_video": per_video,
        "checks": {
            "intervals_eq_impacts_minus_videos": len(intervals) == len(impacts) - 13,
            "both_subset_one_side": all(
                sum(r[f"both_{q:g}_10"] for r in impacts)
                <= sum(max(r[f"left_{q:g}_10"], r[f"right_{q:g}_10"])
                       for r in impacts)
                for q in TARGETS),
            "ratio_finite": bool(np.all(np.isfinite(ratios))),
            "ratio_positive": bool(np.all(ratios > 0)),
        },
    }
    (CAD / "mode_map_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    for p in [FIG / "hist_dt_over_T.svg", FIG / "mode_map_both_sides.svg",
              FIG / "mode_map_2d.svg", FIG / "mode_map_2d_linear.svg",
              FIG / "mode_map_by_video.svg",
              CAD / "mode_map_impacts.csv", CAD / "mode_map_intervals.csv",
              CAD / "mode_map_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary["counts"], indent=1, ensure_ascii=False))
    print("checks:", json.dumps(summary["checks"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
