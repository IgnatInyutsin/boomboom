#!/usr/bin/env python3
"""Графики 1/f^2 от cos(phi) и МНК для all / 1T.

Вход: cad/all_points.csv (единственный мастер-файл).
Выход: fig/invf2_vs_cosphi_all_and_1t.svg,
       fig/ols_invf2_vs_cosphi_all.svg,
       fig/ols_invf2_vs_cosphi_1t.svg,
       cad/ols_summary.json, pic/*.png
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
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
        if str(r.get("used_main", "")).strip() != "1":
            continue
        cos = num(r.get("cos_phi"))
        f = num(r.get("f_real_hz"))
        if not (math.isfinite(cos) and math.isfinite(f) and f > 0):
            continue
        out.append({
            "source": r["source"], "video": r["video"],
            "impact_id": r["impact_id"], "t_video": num(r["t_video"]),
            "cos": cos, "inv_f2": 1.0 / (f * f), "f": f,
            "phase": num(r["phase_deg"]),
            "one_t": int(num(r.get("one_t_main")) == 1),
            "cos_ok": int(cos >= 0.0),
        })
    return out


def ols(points: list[dict]) -> dict:
    pts = [p for p in points if p["cos_ok"]]
    n = len(pts)
    if n < 2:
        return {"n": n, "a": None, "b": None, "r": None, "R2": None,
                "x_min": None, "x_max": None, "resid_std": None}
    x = np.array([p["cos"] for p in pts], float)
    y = np.array([p["inv_f2"] for p in pts], float)
    a, b = np.polyfit(x, y, 1)
    pred = a * x + b
    resid = y - pred
    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else float("nan")
    return {
        "n": n, "a": float(a), "b": float(b), "r": r, "R2": float(r * r),
        "x_min": float(np.min(x)), "x_max": float(np.max(x)),
        "resid_std": float(np.std(resid, ddof=1)) if n > 2 else None,
        "y_min": float(np.min(y)), "y_max": float(np.max(y)),
    }


def style(ax, title: str, n_all: int, n_1t: int) -> None:
    ax.set_xlim(-1.05, 1.05)
    ax.grid(True, color="#d8d8d8", linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("cos φ (высотная фаза)", fontsize=11)
    ax.set_ylabel("1/f², с²", fontsize=11)
    ax.set_title(f"{title}: N = {n_all}" + (f", 1T = {n_1t}" if n_1t >= 0 else ""),
                 fontsize=12, loc="left")


def scatter(ax, points: list[dict], color: str, label: str) -> None:
    ok = [p for p in points if p["cos_ok"]]
    no = [p for p in points if not p["cos_ok"]]
    ax.scatter([p["cos"] for p in ok], [p["inv_f2"] for p in ok],
               s=28, color=color, edgecolor="white", linewidth=0.35,
               alpha=0.85, zorder=3, label=label)
    ax.scatter([p["cos"] for p in no], [p["inv_f2"] for p in no],
               s=26, facecolor="none", edgecolor="#888888", linewidth=0.8,
               alpha=0.75, zorder=2, label="cos φ < 0 (не в МНК)")


def plot_compare(all_pts: list[dict], one_pts: list[dict]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=DPI,
                             sharex=True, sharey=True)
    scatter(axes[0], all_pts, "#1f77b4", "все точки")
    scatter(axes[1], one_pts, "#d95f02", "1T-точки")
    for ax, pts, title in zip(axes, (all_pts, one_pts),
                              ("Все удары", "1T-удары (оба соседних интервала)")):
        style(ax, title, len(pts), sum(p["one_t"] for p in pts))
        ax.axhline(0.0, color="#999999", linewidth=0.7)
        ax.axvline(0.0, color="#999999", linewidth=0.7)
    fig.suptitle("1/f² от cos φ: все точки и строгие 1T-точки", fontsize=14, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "invf2_vs_cosphi_all_and_1t.svg")
    fig.savefig(PIC / "invf2_vs_cosphi_all_and_1t.png")
    plt.close(fig)


def plot_ols(points: list[dict], stats: dict, title: str,
             svg: Path, png: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=DPI)
    scatter(ax, points, "#1f77b4", "cos φ ≥ 0 (в МНК)")
    if stats["n"] >= 2:
        x0, x1 = stats["x_min"], stats["x_max"]
        xx = np.linspace(x0, x1, 100)
        ax.plot(xx, stats["a"] * xx + stats["b"], color="#b2182b",
                linewidth=2.2, zorder=4,
                label=f"OLS: y = {stats['a']:.4f}·x {stats['b']:+.4f}")
    style(ax, title, len(points), sum(p["one_t"] for p in points))
    ax.axhline(0.0, color="#999999", linewidth=0.7)
    ax.axvline(0.0, color="#999999", linewidth=0.7)
    txt = (f"МНК только cos φ ≥ 0\n"
           f"n = {stats['n']}\n"
           f"a = {stats['a']:.5f} с²\n"
           f"b = {stats['b']:+.5f} с²\n"
           f"r = {stats['r']:.4f}\n"
           f"R² = {stats['R2']:.4f}\n"
           f"resid std = {stats['resid_std']:.5f}")
    ax.text(0.015, 0.975, txt, transform=ax.transAxes, ha="left", va="top",
            fontsize=9, family="monospace",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92), zorder=5)
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    fig.tight_layout()
    fig.savefig(svg)
    fig.savefig(png)
    plt.close(fig)


def ols_swapped(points: list[dict]) -> dict:
    """МНК cos φ = a·(1/f²) + b; только cos φ >= 0."""
    pts = [p for p in points if p["cos_ok"]]
    n = len(pts)
    if n < 2:
        return {"n": n, "a": None, "b": None, "r": None, "R2": None,
                "x_min": None, "x_max": None, "resid_std": None}
    x = np.array([p["inv_f2"] for p in pts], float)
    y = np.array([p["cos"] for p in pts], float)
    a, b = np.polyfit(x, y, 1)
    pred = a * x + b
    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else float("nan")
    return {
        "n": n, "a": float(a), "b": float(b), "r": r, "R2": float(r * r),
        "x_min": float(np.min(x)), "x_max": float(np.max(x)),
        "resid_std": float(np.std(y - pred, ddof=1)) if n > 2 else None,
        "y_min": float(np.min(y)), "y_max": float(np.max(y)),
    }


def plot_cos_vs_invf2(points: list[dict], stats: dict) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 6.5), dpi=DPI)
    ok = [p for p in points if p["cos_ok"]]
    no = [p for p in points if not p["cos_ok"]]
    ax.scatter([p["inv_f2"] for p in ok], [p["cos"] for p in ok],
               s=34, color="#d95f02", edgecolor="white", linewidth=0.4,
               alpha=0.88, zorder=3, label="cos φ ≥ 0 (в МНК)")
    ax.scatter([p["inv_f2"] for p in no], [p["cos"] for p in no],
               s=32, facecolor="none", edgecolor="#888888", linewidth=0.9,
               alpha=0.8, zorder=2, label="cos φ < 0 (не в МНК)")
    if stats["n"] >= 2:
        x0, x1 = stats["x_min"], stats["x_max"]
        xx = np.linspace(x0, x1, 100)
        ax.plot(xx, stats["a"] * xx + stats["b"], color="#b2182b",
                linewidth=2.2, zorder=4,
                label=f"OLS: cos φ = {stats['a']:.4f}·(1/f²) {stats['b']:+.4f}")
    ax.set_xlabel("1/f², с²", fontsize=11)
    ax.set_ylabel("cos φ (высотная фаза)", fontsize=11)
    ax.set_title(f"1T-удары: cos φ от 1/f²; N = {len(points)}", fontsize=12, loc="left")
    ax.grid(True, color="#d8d8d8", linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.axhline(0.0, color="#999999", linewidth=0.7)
    txt = (f"МНК только cos φ ≥ 0\n"
           f"n = {stats['n']}\n"
           f"a = {stats['a']:.4f}\n"
           f"b = {stats['b']:+.4f}\n"
           f"r = {stats['r']:.4f}\n"
           f"R² = {stats['R2']:.4f}\n"
           f"resid std = {stats['resid_std']:.4f}")
    ax.text(0.015, 0.975, txt, transform=ax.transAxes, ha="left", va="top",
            fontsize=9, family="monospace",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92), zorder=5)
    ax.legend(loc="lower right", fontsize=8.5, frameon=True)
    fig.tight_layout()
    fig.savefig(FIG / "1t_cos_vs_invf2.svg")
    fig.savefig(PIC / "1t_cos_vs_invf2.png")
    plt.close(fig)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    points = load()
    all_pts = points
    one_pts = [p for p in points if p["one_t"] == 1]
    all_stats = ols(all_pts)
    one_stats = ols(one_pts)
    one_swapped = ols_swapped(one_pts)

    plot_compare(all_pts, one_pts)
    plot_ols(all_pts, all_stats, "Все удары: 1/f² от cos φ",
             FIG / "ols_invf2_vs_cosphi_all.svg",
             PIC / "ols_invf2_vs_cosphi_all.png")
    plot_ols(one_pts, one_stats, "1T-удары: 1/f² от cos φ",
             FIG / "ols_invf2_vs_cosphi_1t.svg",
             PIC / "ols_invf2_vs_cosphi_1t.png")
    plot_cos_vs_invf2(one_pts, one_swapped)

    summary = {
        "source": "stages/movie06/cad/all_points.csv",
        "method": {
            "x": "cos_phi (height-based phase, phi=0 at upward mean crossing)",
            "y": "1/f^2, f = 16/T",
            "ols": "numpy.polyfit(x, y, 1) only for cos_phi >= 0",
            "line": "only within x_min..x_max of fitted points",
            "datasets": {
                "all": "used_main == 1",
                "1t": "used_main == 1 and one_t_main == 1 (strict both neighbours + movie02_exp published)",
            },
        },
        "all": all_stats,
        "one_t": one_stats,
        "one_t_cos_vs_invf2": one_swapped,
        "counts": {
            "all_points": len(all_pts),
            "all_fit": sum(p["cos_ok"] for p in all_pts),
            "all_cos_negative": sum(not p["cos_ok"] for p in all_pts),
            "one_t_points": len(one_pts),
            "one_t_fit": sum(p["cos_ok"] for p in one_pts),
            "one_t_cos_negative": sum(not p["cos_ok"] for p in one_pts),
        },
        "checks": {
            "all_fit_plus_negative": all_stats["n"] + sum(not p["cos_ok"] for p in all_pts)
            == len(all_pts),
            "one_fit_plus_negative": one_stats["n"] + sum(not p["cos_ok"] for p in one_pts)
            == len(one_pts),
            "one_subset_all": len(one_pts) <= len(all_pts),
        },
    }
    (CAD / "ols_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for path in [FIG / "invf2_vs_cosphi_all_and_1t.svg",
                 FIG / "ols_invf2_vs_cosphi_all.svg",
                 FIG / "ols_invf2_vs_cosphi_1t.svg",
                 FIG / "1t_cos_vs_invf2.svg",
                 CAD / "ols_summary.json"]:
        assert path.exists() and path.stat().st_size > 0, path
        print(path.relative_to(STAGE), path.stat().st_size, "байт")
    print(json.dumps(summary["counts"], indent=1, ensure_ascii=False))
    print("all", json.dumps(all_stats, indent=1, ensure_ascii=False))
    print("1t", json.dumps(one_stats, indent=1, ensure_ascii=False))
    print("1t cos vs 1/f2", json.dumps(one_swapped, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
