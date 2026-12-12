#!/usr/bin/env python3
"""video9: Poincaré section (z_rel, v_rel) при phi=0 и фазовый портрет.

Выход:
  fig/video9_poincare_zv_phi0.svg
  pic/video9_poincare_zv_phi0.png
  cad/video9_poincare_zv_phi0.csv
  cad/video9_poincare_zv_phi0_summary.json
  fig/video9_phase_portrait_table_ball.svg
  pic/video9_phase_portrait_table_ball.png
  cad/video9_phase_portrait_table_ball_summary.json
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
VIDEO = STAGES / "movie04" / "video9"
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
DPI = 220
K = 16.0
WINDOW = (40.0, 50.0)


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


def load_frames() -> dict:
    rows = [r for r in read_csv(VIDEO / "cad" / "measurements.csv")
            if r.get("row_type") == "frame"]
    t = np.array([num(r.get("t_video")) for r in rows], float)
    zt = np.array([num(r.get("z_table_mm")) for r in rows], float)
    zb = np.array([num(r.get("z_ball_bottom_mm")) for r in rows], float)
    vt = np.array([num(r.get("v_table_real_mm_s")) for r in rows], float)
    vb = np.array([num(r.get("v_ball_real_mm_s")) for r in rows], float)
    valid = np.array([int(num(r.get("valid_ball")) == 1) for r in rows], int)
    keep = np.isfinite(t) & np.isfinite(zt)
    return {"t": t[keep], "zt": zt[keep], "zb": zb[keep], "vt": vt[keep],
            "vb": vb[keep], "valid": valid[keep]}


def fill_table_velocity(d: dict) -> None:
    if np.all(np.isfinite(d["vt"])):
        return
    good = np.isfinite(d["zt"])
    z = np.where(good, d["zt"], np.nan)
    # continuous fill only for savgol
    filled = z.copy()
    idx = np.where(good)[0]
    if len(idx) > 20:
        filled = np.interp(np.arange(len(z)), idx, z[idx])
        dt = float(np.median(np.diff(d["t"])))
        v = savgol_filter(filled, 17, 3, deriv=1) * K / dt
        d["vt"] = np.where(np.isfinite(d["vt"]), d["vt"], v)
    d["vt_source"] = "provided_or_savgol"


def fill_ball_velocity(d: dict) -> None:
    """Если v_ball_real пустая — производная z_ball_bottom по сегментам."""
    t, zb, valid, vb = d["t"], d["zb"], d["valid"], d["vb"]
    out = vb.copy()
    gaps = np.diff(t)
    med = np.median(gaps[gaps > 0]) if np.any(gaps > 0) else 0.033
    breaks = np.where(gaps > max(0.1, 4 * med))[0] + 1
    starts = np.r_[0, breaks]
    ends = np.r_[breaks, len(t)]
    for a, b in zip(starts, ends):
        sel = np.arange(a, b)
        sel = sel[(valid[sel] == 1) & np.isfinite(zb[sel])]
        if len(sel) < 9:
            continue
        tt = t[sel]
        zz = zb[sel]
        win = min(11, len(sel) - (1 - len(sel) % 2))
        if win % 2 == 0:
            win -= 1
        if win < 7:
            continue
        dt_seg = float(np.median(np.diff(tt)))
        v = savgol_filter(zz, win, 2, deriv=1) * K / dt_seg
        for k, vv in zip(sel, v):
            if not math.isfinite(out[k]):
                out[k] = vv
    d["vb"] = out


def crossings(d: dict, period: float) -> list[float]:
    t, zt = d["t"], d["zt"]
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
    best = None
    best_dt = float("inf")
    for j in (k - 1, k, k + 1):
        if 0 <= j < len(t) and valid[j] and math.isfinite(d["zb"][j]):
            dt = abs(t[j] - tc)
            if dt < best_dt:
                best, best_dt = j, dt
    return best if best_dt <= max_gap else None


def poincare(d: dict, period: float) -> dict:
    cs = crossings(d, period)
    rows = []
    skipped = 0
    for tc in cs:
        j = nearest_valid(d, tc)
        if j is None:
            skipped += 1
            continue
        z_rel = float(d["zb"][j] - d["zt"][j])
        v_rel = float((d["vb"][j] - d["vt"][j]) / 1000.0)
        if not (math.isfinite(z_rel) and math.isfinite(v_rel)):
            skipped += 1
            continue
        rows.append({"t_cross": tc, "t_frame": d["t"][j], "z_rel_mm": z_rel,
                     "v_rel_m_s": v_rel})
    fig, ax = plt.subplots(figsize=(9.4, 7.4), dpi=DPI)
    x = np.array([r["z_rel_mm"] for r in rows], float)
    y = np.array([r["v_rel_m_s"] for r in rows], float)
    tt = np.array([r["t_cross"] for r in rows], float)
    sc = ax.scatter(x, y, c=tt, cmap="viridis", s=34, alpha=0.85,
                    edgecolor="white", linewidth=0.25, zorder=3)
    ax.axhline(0.0, color="#999999", linewidth=0.7)
    ax.axvline(0.0, color="#999999", linewidth=0.7)
    ax.set_xlabel("z_ball − z_table, мм")
    ax.set_ylabel("v_ball − v_table, м/с")
    ax.set_title("video9: Poincaré section при φ = 0 (переход стола вверх)",
                 loc="left", fontsize=11.5)
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.set_axisbelow(True)
    cb = fig.colorbar(sc, ax=ax, pad=0.02)
    cb.set_label("t видео, с", fontsize=9)
    ax.text(0.015, 0.975,
            f"переходов: {len(cs)}\nточек: {len(rows)}\nпропущено: {skipped}",
            transform=ax.transAxes, ha="left", va="top", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    fig.tight_layout()
    fig.savefig(FIG / "video9_poincare_zv_phi0.svg")
    fig.savefig(PIC / "video9_poincare_zv_phi0.png")
    plt.close(fig)
    with open(CAD / "video9_poincare_zv_phi0.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["t_cross", "t_frame", "z_rel_mm",
                                           "v_rel_m_s"])
        w.writeheader()
        for r in rows:
            w.writerow({k: f"{v:.6f}" for k, v in r.items()})
    summary = {
        "video": "video9",
        "section": "phi=0 (upward mean crossing of table)",
        "n_crossings": len(cs),
        "n_points": len(rows),
        "n_skipped_no_ball": skipped,
        "z_rel_range_mm": [float(np.min(x)), float(np.max(x))] if len(x) else None,
        "v_rel_range_m_s": [float(np.min(y)), float(np.max(y))] if len(y) else None,
        "checks": {
            "crossings_positive": len(cs) > 0,
            "points_le_crossings": len(rows) <= len(cs),
            "all_finite": bool(np.all(np.isfinite(x)) and np.all(np.isfinite(y))),
        },
    }
    (CAD / "video9_poincare_zv_phi0_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    return summary


def phase_portrait(d: dict) -> dict:
    t0, t1 = WINDOW
    sel = (d["t"] >= t0) & (d["t"] <= t1)
    t = d["t"][sel]
    zt, zb = d["zt"][sel], d["zb"][sel]
    vt = d["vt"][sel] / 1000.0
    vb = d["vb"][sel] / 1000.0
    valid = d["valid"][sel]
    # сегменты для шарика
    segs = []
    start = None
    for i in range(len(t)):
        ok = valid[i] == 1 and math.isfinite(zb[i])
        if ok and start is None:
            start = i
        if (not ok or i == len(t) - 1) and start is not None:
            end = i if not ok else i + 1
            if end - start >= 3:
                segs.append((start, end))
            start = None
    impacts = []
    for r in read_csv(VIDEO / "cad" / "impacts.csv"):
        ti = num(r.get("t_video"))
        if math.isfinite(ti) and t0 <= ti <= t1:
            j = int(np.argmin(np.abs(t - ti)))
            impacts.append({
                "id": r["id"], "t": ti,
                "zt": zt[j], "vt": vt[j],
                "zb": zb[j] if math.isfinite(zb[j]) else float("nan"),
                "vb": vb[j] if math.isfinite(vb[j]) else float("nan"),
            })
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=DPI)
    ax = axes[0]
    ax.plot(zt, vt, color="#1f77b4", linewidth=1.2, alpha=0.8)
    if impacts:
        ax.scatter([p["zt"] for p in impacts], [p["vt"] for p in impacts],
                   marker="x", s=45, color="#d62728", linewidth=1.4,
                   zorder=4, label="удары")
    ax.set_xlabel("z_table, мм")
    ax.set_ylabel("v_table, м/с")
    ax.set_title("Стол: фазовый портрет", loc="left")
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.axhline(0.0, color="#999999", linewidth=0.6)
    ax.axvline(0.0, color="#999999", linewidth=0.6)
    ax.legend(fontsize=8)
    ax = axes[1]
    for a, b in segs:
        ax.plot(zb[a:b], vb[a:b], color="#e66101", linewidth=1.2, alpha=0.85)
    if impacts:
        ax.scatter([p["zb"] for p in impacts], [p["vb"] for p in impacts],
                   marker="x", s=45, color="#d62728", linewidth=1.4,
                   zorder=4, label="удары")
    ax.set_xlabel("z_ball_bottom, мм")
    ax.set_ylabel("v_ball, м/с")
    ax.set_title("Шарик: фазовый портрет", loc="left")
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.axhline(0.0, color="#999999", linewidth=0.6)
    ax.axvline(0.0, color="#999999", linewidth=0.6)
    ax.legend(fontsize=8)
    fig.suptitle(f"video9: фазовые портреты, окно {t0:g}…{t1:g} с",
                 fontsize=12.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "video9_phase_portrait_table_ball.svg")
    fig.savefig(PIC / "video9_phase_portrait_table_ball.png")
    plt.close(fig)
    summary = {
        "video": "video9",
        "window_s": [t0, t1],
        "n_frames": int(len(t)),
        "n_impacts": len(impacts),
        "n_ball_segments": len(segs),
        "valid_ball_frac": float(np.mean(valid == 1)) if len(valid) else None,
        "z_table_range_mm": [float(np.nanmin(zt)), float(np.nanmax(zt))],
        "v_table_range_m_s": [float(np.nanmin(vt)), float(np.nanmax(vt))],
        "z_ball_range_mm": [float(np.nanmin(zb)), float(np.nanmax(zb))],
        "v_ball_range_m_s": [float(np.nanmin(vb)), float(np.nanmax(vb))],
        "checks": {
            "impacts_in_window": len(impacts) > 0,
            "ball_segments": len(segs) > 0,
        },
    }
    (CAD / "video9_phase_portrait_table_ball_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    return summary


def main() -> None:
    d = load_frames()
    fill_table_velocity(d)
    fill_ball_velocity(d)
    period = 1.434
    s1 = poincare(d, period)
    s2 = phase_portrait(d)
    for p in [FIG / "video9_poincare_zv_phi0.svg",
              PIC / "video9_poincare_zv_phi0.png",
              CAD / "video9_poincare_zv_phi0.csv",
              CAD / "video9_poincare_zv_phi0_summary.json",
              FIG / "video9_phase_portrait_table_ball.svg",
              PIC / "video9_phase_portrait_table_ball.png",
              CAD / "video9_phase_portrait_table_ball_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print("Poincare:", json.dumps(s1, indent=1, ensure_ascii=False))
    print("Phase portrait:", json.dumps(s2, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
