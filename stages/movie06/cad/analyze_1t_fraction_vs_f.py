#!/usr/bin/env python3
"""Доля 1T-ударов среди всех ударов в зависимости от частоты.

P1(f) = N_1T(f) / N_all(f)

Основной 1T: one_t_strict_main=1 (оба соседних интервала 1T).
Диагностика: one_t_any_raw=1 (хотя бы один сосед).
Ищется ступенчатая точка перехода f* (бифуркация) и f50 логистики.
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
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
IN = CAD / "all_points.csv"
G = 9.81
A_FIXED = 0.005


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


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, center - half), min(1.0, center + half)


def step_fit(f: np.ndarray, p: np.ndarray, n: np.ndarray,
             lo: float, hi: float) -> dict:
    """Минимум взвешенного SSE для двух постоянных уровней."""
    best = None
    for cut in np.arange(lo, hi + 1e-9, 0.5):
        left = f < cut
        right = ~left
        if left.sum() < 2 or right.sum() < 2:
            continue
        def wmean(mask):
            w = n[mask]
            return float(np.sum(p[mask] * w) / np.sum(w))
        pl, pr = wmean(left), wmean(right)
        model = np.where(left, pl, pr)
        sse = float(np.sum(n * (p - model) ** 2))
        if best is None or sse < best["sse"]:
            best = dict(cut=float(cut), p_left=pl, p_right=pr, sse=sse)
    return best or {}


def logistic(x, low, high, f50, width):
    return low + (high - low) / (1.0 + np.exp((x - f50) / width))


def main() -> None:
    rows = [r for r in csv.DictReader(open(IN, encoding="utf-8-sig"))
            if r.get("used_main") == "1" and r.get("video") != "video6"]
    f = np.array([num(r.get("f_real_hz")) for r in rows], float)
    strict = np.array([1 if r.get("one_t_strict_main") == "1" else 0
                       for r in rows], float)
    any_side = np.array([1 if r.get("one_t_any_raw") == "1" else 0
                         for r in rows], float)
    ok = np.isfinite(f) & (f > 0)
    f, strict, any_side = f[ok], strict[ok], any_side[ok]

    edges = np.arange(6.0, 12.01, 0.5)
    bins = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (f >= a) & (f < b)
        n = int(m.sum())
        if n == 0:
            continue
        ks = int(strict[m].sum())
        ka = int(any_side[m].sum())
        lo, hi = wilson(ks, n)
        bins.append(dict(
            f_lo=float(a), f_hi=float(b), f_mid=float((a + b) / 2),
            n=n, n_strict=ks, p_strict=ks / n, ci_lo=lo, ci_hi=hi,
            n_any=ka, p_any=ka / n,
        ))

    # Плотность 1T считаем по any-side; strict слишком редкий для формы.
    fit_bins = [b for b in bins if b["n"] >= 20 and 8.0 <= b["f_mid"] <= 10.5]
    fb = np.array([b["f_mid"] for b in fit_bins], float)
    pa_fit = np.array([b["p_any"] for b in fit_bins], float)
    ns = np.array([b["n"] for b in fit_bins], float)
    step = step_fit(fb, pa_fit, ns, 8.0, 10.5)

    logit = {}
    try:
        popt, _ = curve_fit(logistic, fb, pa_fit,
                            p0=[0.24, 0.39, 9.9, 0.3],
                            sigma=1.0 / np.sqrt(ns), absolute_sigma=False,
                            maxfev=20000)
        low, high, f50, width = [float(x) for x in popt]
        logit = dict(low=low, high=high, f50=f50, width=width)
    except Exception as exc:  # noqa: BLE001
        logit = dict(error=str(exc))
    if "f50" in logit and np.isfinite(logit.get("width", np.nan)):
        w = abs(logit["width"])
        trans_lo = logit["f50"] - w * math.log(3.0)
        trans_hi = logit["f50"] + w * math.log(3.0)
    else:
        trans_lo = trans_hi = float("nan")

    f_gamma2 = math.sqrt(2.0 * G / (A_FIXED * (2.0 * math.pi) ** 2))
    summary = dict(
        source="movie06/cad/all_points.csv",
        selection="used_main=1; video6 excluded; A=5mm fixed",
        metric="P1T(f)=N_1T(f)/N_all(f)",
        primary_1t="one_t_any_raw=1 (хотя бы один соседний интервал 1T)",
        diagnostic_1t="one_t_strict_main=1 (оба соседа; слишком редкий для формы)",
        bins=bins,
        fit_bins=[b["f_mid"] for b in fit_bins],
        step=step,
        logistic=logit,
        transition_interval_hz=[trans_lo, trans_hi],
        f_gamma2_hz=f_gamma2,
        n_total=len(f), n_strict=int(strict.sum()),
        n_any=int(any_side.sum()),
    )
    (CAD / "one_t_fraction_vs_f_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    with open(CAD / "one_t_fraction_vs_f.csv", "w", newline="",
              encoding="utf-8") as fh:
        fields = ["f_lo", "f_hi", "f_mid", "n", "n_strict", "p_strict",
                  "ci_lo", "ci_hi", "n_any", "p_any"]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for b in bins:
            w.writerow({k: (f"{b[k]:.8f}" if isinstance(b[k], float)
                            else b[k]) for k in fields})

    x = np.array([b["f_mid"] for b in bins], float)
    p = np.array([b["p_strict"] for b in bins], float)
    n = np.array([b["n"] for b in bins], float)
    plo = np.array([b["ci_lo"] for b in bins], float)
    phi = np.array([b["ci_hi"] for b in bins], float)
    pa = np.array([b["p_any"] for b in bins], float)

    fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True,
                             gridspec_kw=dict(height_ratios=[2.2, 1.0]))
    ax = axes[0]
    ax.plot(x, pa, "s--", ms=4, color="#dd8452", alpha=0.85,
            label="1T хотя бы с одной стороны (основная)")
    ax.errorbar(x, p, yerr=[p - plo, phi - p], fmt="o", ms=4.5,
                color="#1f4e79", ecolor="#7fa6c9", capsize=2,
                label="строгий 1T (оба соседа), диагностика")
    if "f50" in logit:
        xx = np.linspace(8.0, 10.5, 300)
        ax.plot(xx, logistic(xx, logit["low"], logit["high"],
                             logit["f50"], logit["width"]),
                color="#9467bd", lw=1.8, label="логистика")
        ax.axvspan(trans_lo, trans_hi, color="#9467bd", alpha=0.13, zorder=0,
                   label=f"интервал {trans_lo:.2f}…{trans_hi:.2f} Гц")
        ax.axvline(logit["f50"], color="#9467bd", lw=1.1, ls="-.",
                   label=f"f50={logit['f50']:.2f} Гц")
    if step:
        ax.axvline(step["cut"], color="#d62728", lw=1.3, ls="--",
                   label=f"ступень {step['cut']:.2f} Гц")
    ax.axvline(f_gamma2, color="#2ca02c", lw=1.2, ls=":",
               label=f"Γ=2 → f≈{f_gamma2:.2f} Гц")
    ax.set_ylabel("доля 1T среди всех ударов")
    ax.set_title("Плотность 1T-ударов по частоте; A=5 мм фиксирована",
                 loc="left", fontsize=12)
    ax.grid(True, color="#d0d0d0", lw=0.5, alpha=0.7)
    ax.legend(fontsize=7.0, loc="upper right", frameon=True, framealpha=0.92)
    ax.set_ylim(0, max(0.55, float(np.nanmax(phi)) * 1.1))

    ax = axes[1]
    ax.bar(x - 0.1, n, width=0.2, color="#777777", alpha=0.7, label="N all")
    ax.bar(x + 0.1, [b["n_any"] for b in bins], width=0.2,
           color="#dd8452", alpha=0.8, label="N any 1T")
    ax.set_ylabel("число ударов")
    ax.set_xlabel("f = 16/T, Гц")
    ax.grid(True, axis="y", color="#d0d0d0", lw=0.5, alpha=0.7)
    ax.legend(fontsize=7.5, loc="upper right", frameon=True, framealpha=0.92)
    fig.tight_layout()
    fig.savefig(FIG / "one_t_fraction_vs_f.svg")
    fig.savefig(PIC / "one_t_fraction_vs_f.png")
    plt.close(fig)

    print("bins:")
    for b in bins:
        print(f"{b['f_lo']:.1f}-{b['f_hi']:.1f}: N={b['n']:3d} "
              f"strict={b['n_strict']:2d} p={b['p_strict']:.3f} "
              f"any={b['p_any']:.3f}")
    print("step:", step)
    print("logistic:", logit)
    print("f(Γ=2):", f_gamma2)


if __name__ == "__main__":
    main()
