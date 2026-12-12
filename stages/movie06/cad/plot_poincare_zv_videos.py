#!/usr/bin/env python3
"""Poincaré section (z_rel, v_rel) при phi=0 для video8 и video10.

x = z_ball_bottom - z_table
y = v_ball_real - v_table_real (м/с)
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
from scipy.signal import savgol_filter

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
STAGES = STAGE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
DPI = 220
K = 16.0
VIDEOS = (8, 10)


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


def load(video: int) -> dict:
    base = STAGES / "movie04" / f"video{video}"
    rows = [r for r in read_csv(base / "cad" / "measurements.csv")
            if r.get("row_type") == "frame"]
    t = np.array([num(r.get("t_video")) for r in rows], float)
    zt = np.array([num(r.get("z_table_mm")) for r in rows], float)
    zb = np.array([num(r.get("z_ball_bottom_mm")) for r in rows], float)
    vt = np.array([num(r.get("v_table_real_mm_s")) for r in rows], float)
    vb = np.array([num(r.get("v_ball_real_mm_s")) for r in rows], float)
    valid = np.array([int(num(r.get("valid_ball")) == 1) for r in rows], int)
    keep = np.isfinite(t) & np.isfinite(zt)
    summary = json.loads((base / "cad" / "summary.json").read_text(encoding="utf-8"))
    return {"video": video, "t": t[keep], "zt": zt[keep], "zb": zb[keep],
            "vt": vt[keep], "vb": vb[keep], "valid": valid[keep],
            "period": float(summary.get("table_period_s", 1.8))}


def fill_velocities(d: dict) -> None:
    t = d["t"]
    dt = float(np.median(np.diff(t)))
    # table
    if not np.all(np.isfinite(d["vt"])):
        good = np.isfinite(d["zt"])
        idx = np.where(good)[0]
        filled = np.interp(np.arange(len(d["zt"])), idx, d["zt"][idx])
        v = savgol_filter(filled, 17, 3, deriv=1) * K / dt
        d["vt"] = np.where(np.isfinite(d["vt"]), d["vt"], v)
    # ball: fill only blanks by segment derivative
    out = d["vb"].copy()
    gaps = np.diff(t)
    med = np.median(gaps[gaps > 0]) if np.any(gaps > 0) else 0.033
    cuts = np.where(gaps > max(0.1, 4 * med))[0] + 1
    starts = np.r_[0, cuts]
    ends = np.r_[cuts, len(t)]
    for a, b in zip(starts, ends):
        sel = np.arange(a, b)
        sel = sel[(d["valid"][sel] == 1) & np.isfinite(d["zb"][sel])]
        if len(sel) < 9:
            continue
        tt, zz = t[sel], d["zb"][sel]
        win = min(11, len(sel) - (1 - len(sel) % 2))
        if win % 2 == 0:
            win -= 1
        if win < 7:
            continue
        v = savgol_filter(zz, win, 2, deriv=1) * K / float(np.median(np.diff(tt)))
        for k, vv in zip(sel, v):
            if not math.isfinite(out[k]):
                out[k] = vv
    d["vb"] = out


def crossings(d: dict) -> list[float]:
    t, zt, period = d["t"], d["zt"], d["period"]
    dt = float(np.median(np.diff(t)))
    fps = 1.0 / dt
    win = int(round(2.2 * period * fps))
    win += (win % 2 == 0)
    win = max(7, min(win, len(zt) - (1 - len(zt) % 2)))
    if win % 2 == 0:
        win -= 1
    trend = savgol_filter(zt, win, 2, mode="interp")
    zd = zt - trend
    out = []
    for i in range(1, len(zd)):
        a, b = zd[i - 1], zd[i]
        if a < 0.0 <= b and b != a:
            out.append(float(t[i - 1] - a * (t[i] - t[i - 1]) / (b - a)))
    return out


def nearest_valid(d: dict, tc: float, max_gap: float = 0.12) -> int | None:
    t, valid = d["t"], d["valid"]
    k = int(np.searchsorted(t, tc))
    best, best_dt = None, float("inf")
    for j in (k - 1, k, k + 1):
        if 0 <= j < len(t) and valid[j] and math.isfinite(d["zb"][j]):
            dd = abs(t[j] - tc)
            if dd < best_dt:
                best, best_dt = j, dd
    return best if best_dt <= max_gap else None


def compute(d: dict) -> dict:
    fill_velocities(d)
    cs = crossings(d)
    rows = []
    skipped = 0
    for tc in cs:
        j = nearest_valid(d, tc)
        if j is None:
            skipped += 1
            continue
        z = float(d["zb"][j] - d["zt"][j])
        v = float((d["vb"][j] - d["vt"][j]) / 1000.0)
        if not (math.isfinite(z) and math.isfinite(v)):
            skipped += 1
            continue
        rows.append({"t_cross": tc, "t_frame": d["t"][j],
                     "z_rel_mm": z, "v_rel_m_s": v})
    return {"rows": rows, "crossings": cs, "skipped": skipped}


def plot_single(d: dict, res: dict) -> None:
    rows = res["rows"]
    x = np.array([r["z_rel_mm"] for r in rows], float)
    y = np.array([r["v_rel_m_s"] for r in rows], float)
    tt = np.array([r["t_cross"] for r in rows], float)
    fig, ax = plt.subplots(figsize=(9.4, 7.4), dpi=DPI)
    sc = ax.scatter(x, y, c=tt, cmap="viridis", s=34, alpha=0.85,
                    edgecolor="white", linewidth=0.25, zorder=3)
    ax.axhline(0.0, color="#999999", linewidth=0.7)
    ax.axvline(0.0, color="#999999", linewidth=0.7)
    ax.set_xlabel("z_ball − z_table, мм")
    ax.set_ylabel("v_ball − v_table, м/с")
    ax.set_title(f"video{d['video']}: Poincaré section при φ = 0", loc="left",
                 fontsize=11.5)
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.set_axisbelow(True)
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.set_label("t видео, с", fontsize=9)
    ax.text(0.015, 0.975,
            f"переходов: {len(res['crossings'])}\n"
            f"точек: {len(rows)}\nпропущено: {res['skipped']}",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    fig.tight_layout()
    fig.savefig(FIG / f"video{d['video']}_poincare_zv_phi0.svg")
    fig.savefig(PIC / f"video{d['video']}_poincare_zv_phi0.png")
    plt.close(fig)


def plot_compare(results: dict[int, dict]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=DPI)
    for ax, video in zip(axes, VIDEOS):
        rows = results[video]["rows"]
        x = np.array([r["z_rel_mm"] for r in rows], float)
        y = np.array([r["v_rel_m_s"] for r in rows], float)
        tt = np.array([r["t_cross"] for r in rows], float)
        sc = ax.scatter(x, y, c=tt, cmap="viridis", s=18, alpha=0.75,
                        edgecolor="none", zorder=3)
        ax.axhline(0.0, color="#999999", linewidth=0.6)
        ax.axvline(0.0, color="#999999", linewidth=0.6)
        ax.set_xlabel("z_ball − z_table, мм")
        ax.set_ylabel("v_ball − v_table, м/с")
        ax.set_title(f"video{video}: N={len(rows)}", loc="left", fontsize=10.5)
        ax.grid(True, color="#d8d8d8", linewidth=0.6)
        ax.set_axisbelow(True)
    fig.suptitle("Poincaré section при φ=0: video8 и video10", fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "poincare_zv_video8_video10.svg")
    fig.savefig(PIC / "poincare_zv_video8_video10.png")
    plt.close(fig)


def main() -> None:
    results = {}
    for video in VIDEOS:
        d = load(video)
        res = compute(d)
        results[video] = res
        plot_single(d, res)
        x = np.array([r["z_rel_mm"] for r in res["rows"]], float)
        y = np.array([r["v_rel_m_s"] for r in res["rows"]], float)
        with open(CAD / f"video{video}_poincare_zv_phi0.csv", "w", newline="",
                  encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["t_cross", "t_frame",
                                               "z_rel_mm", "v_rel_m_s"])
            w.writeheader()
            for r in res["rows"]:
                w.writerow({k: f"{v:.6f}" for k, v in r.items()})
        summary = {
            "video": f"video{video}",
            "section": "phi=0 (upward mean crossing of table)",
            "period_s": d["period"],
            "n_crossings": len(res["crossings"]),
            "n_points": len(res["rows"]),
            "n_skipped_no_ball": res["skipped"],
            "z_rel_range_mm": [float(np.min(x)), float(np.max(x))] if len(x) else None,
            "v_rel_range_m_s": [float(np.min(y)), float(np.max(y))] if len(y) else None,
            "checks": {
                "crossings_positive": len(res["crossings"]) > 0,
                "points_le_crossings": len(res["rows"]) <= len(res["crossings"]),
                "all_finite": bool(np.all(np.isfinite(x)) and np.all(np.isfinite(y))),
            },
        }
        (CAD / f"video{video}_poincare_zv_phi0_summary.json").write_text(
            json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(summary, indent=1, ensure_ascii=False))
    plot_compare(results)
    for p in [FIG / "poincare_zv_video8_video10.svg",
              PIC / "poincare_zv_video8_video10.png",
              *[FIG / f"video{v}_poincare_zv_phi0.svg" for v in VIDEOS],
              *[PIC / f"video{v}_poincare_zv_phi0.png" for v in VIDEOS],
              *[CAD / f"video{v}_poincare_zv_phi0.csv" for v in VIDEOS],
              *[CAD / f"video{v}_poincare_zv_phi0_summary.json" for v in VIDEOS]]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")


if __name__ == "__main__":
    main()
