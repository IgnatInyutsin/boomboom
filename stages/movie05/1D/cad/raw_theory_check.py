#!/usr/bin/env python3
"""Проверка cos(phi) vs 1/f^2 на СЫРОЙ кромке.

Для video1…video6 используется cad/table.csv (без band-pass),
для video7…video13 — cad/edge_line.csv (до/вместо band-pass; video7/8 уже SG,
это отмечено). Фаза и локальная частота пересчитываются по сырым переходам.

Входные 1T-удары берутся из movie05/cad/phase_vs_freq_impacts.csv (119 ударов).
Сравниваются OLS-наклоны для raw и filtered фаз.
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
ROOT = STAGE.parents[1]
MOVIE04 = ROOT / "movie04"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
VIDEOS = tuple(f"video{i}" for i in range(1, 14))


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


def source_file(video: str) -> Path:
    if video in {f"video{i}" for i in range(7, 14)}:
        return MOVIE04 / video / "cad" / "edge_line.csv"
    return MOVIE04 / video / "cad" / "table.csv"


def load_series(video: str) -> tuple[np.ndarray, np.ndarray, str]:
    p = source_file(video)
    rows = read_csv(p)
    t = np.array([num(r.get("t")) for r in rows], float)
    y = np.array([num(r.get("y")) for r in rows], float)
    keep = np.isfinite(t) & np.isfinite(y)
    name = "edge_line.csv" if p.name == "edge_line.csv" else "table.csv"
    return t[keep], -y[keep], name


def crossings(t: np.ndarray, z: np.ndarray, period: float) -> np.ndarray:
    if len(t) < 20:
        return np.array([])
    fps = 1.0 / float(np.median(np.diff(t)))
    win = int(round(2.2 * period * fps))
    win += (win % 2 == 0)
    win = max(7, min(win, len(z) - (1 - len(z) % 2)))
    if win % 2 == 0:
        win -= 1
    if win < 7 or win >= len(z):
        return np.array([])
    zd = z - savgol_filter(z, win, 2, mode="interp")
    out = []
    for i in range(1, len(zd)):
        if zd[i - 1] < 0 <= zd[i] and zd[i] != zd[i - 1]:
            out.append(t[i - 1] - zd[i - 1] * (t[i] - t[i - 1])
                       / (zd[i] - zd[i - 1]))
    return np.array(out)


def phase_f_at(cross: np.ndarray, tv: float) -> tuple[float, float]:
    if len(cross) < 2:
        return float("nan"), float("nan")
    k = int(np.searchsorted(cross, tv) - 1)
    if k < 0 or k >= len(cross) - 1:
        return float("nan"), float("nan")
    a, b = cross[k], cross[k + 1]
    if not (b > a):
        return float("nan"), float("nan")
    return float(360.0 * (tv - a) / (b - a)), float(16.0 / (b - a))


def near_zero(phi: float, f: float) -> bool:
    return np.isfinite(phi) and np.isfinite(f) and (
        abs(phi) <= 30.0 or abs(phi) >= 330.0) and f < 8.6


def ols(points: list[dict], group: str) -> dict:
    vals = [p for p in points if p["group"] == group and p["used"]]
    if len(vals) < 3:
        return dict(n=len(vals), slope=float("nan"), intercept=float("nan"),
                    r=float("nan"), r2=float("nan"))
    x = np.array([p["inv_f2"] for p in vals], float)
    y = np.array([p["cos"] for p in vals], float)
    a, b = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    return dict(n=len(vals), slope=float(a), intercept=float(b), r=r, r2=r * r)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    series_impacts = read_csv(STAGE.parent / "cad" / "phase_vs_freq_impacts.csv")
    by_video = {}
    for r in series_impacts:
        by_video.setdefault(r["video"], []).append(r)

    points = []
    counts = {}
    for v in VIDEOS:
        t, z, source = load_series(v)
        imp = by_video.get(v, [])
        if not imp:
            continue
        times = np.array([num(r.get("t_video_s")) for r in imp], float)
        t0, t1 = float(np.nanmin(times)), float(np.nanmax(times))
        sel = (t >= t0) & (t <= t1)
        tt, zz = t[sel], z[sel]
        try:
            s = json.loads((MOVIE04 / v / "cad" / "summary.json")
                           .read_text(encoding="utf-8"))
            period = float(s.get("table_period_s", 1.7))
        except Exception:
            period = 1.7
        cr = crossings(tt, zz, period)
        ok = skipped = 0
        for r in imp:
            tv = num(r.get("t_video_s"))
            phr, fraw = phase_f_at(cr, tv)
            pf = num(r.get("phase_deg"))
            ff = num(r.get("f_hz"))
            if not (np.isfinite(phr) and np.isfinite(fraw)):
                skipped += 1
                continue
            ok += 1
            for label, phi, f in (("raw", phr, fraw), ("filtered", pf, ff)):
                if not (np.isfinite(phi) and np.isfinite(f) and f > 0):
                    continue
                y = float(math.cos(math.radians(phi)))
                group = "near_zero" if near_zero(phi, f) else (
                    "upper" if y >= 0 else "lower")
                points.append(dict(
                    video=v, source=source, variant=label,
                    impact_id=r.get("impact_id", ""), t_video=tv,
                    phase_deg=phi, f_hz=f, inv_f2=1.0 / (f * f), cos=y,
                    group=group, used=group != "near_zero",
                ))
        counts[v] = dict(impacts=len(imp), phase_ok=ok, skipped=skipped,
                         source=source)

    # OLS по всем 13 видео, отдельно raw/filtered
    ols_summary = {}
    for label in ("raw", "filtered"):
        sub = [p for p in points if p["variant"] == label]
        ols_summary[label] = dict(
            upper=ols(sub, "upper"), lower=ols(sub, "lower"),
            near_zero=sum(p["group"] == "near_zero" for p in sub),
            n=len(sub),
        )

    fields = ["video", "source", "variant", "impact_id", "t_video",
              "phase_deg", "f_hz", "inv_f2", "cos", "group", "used"]
    with open(STAGE / "cad" / "raw_theory_points.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in points:
            w.writerow({k: (f"{p[k]:.8f}" if isinstance(p[k], float)
                            and np.isfinite(p[k]) else p[k]) for k in fields})

    summary = dict(
        method=dict(
            raw_sources={
                "video1…video6": "cad/table.csv",
                "video7…video13": "cad/edge_line.csv",
            },
            phase="recomputed from raw upward crossings; f=16/T of that cycle",
            filtered="phase_deg/f_hz from phase_vs_freq_impacts.csv",
            near_zero="|phi|<=30 or >=330, f<8.6 excluded from OLS",
        ),
        counts=counts,
        ols=ols_summary,
    )
    (STAGE / "cad" / "raw_theory_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    # plot raw points + OLS
    fig, ax = plt.subplots(figsize=(10, 6.5))
    colors = {"upper": "#1f77b4", "lower": "#d62728", "near_zero": "#ff7f0e"}
    for group in ("upper", "lower", "near_zero"):
        sub = [p for p in points if p["variant"] == "raw" and p["group"] == group]
        if sub:
            ax.scatter([p["inv_f2"] for p in sub], [p["cos"] for p in sub],
                       s=18, alpha=0.65, color=colors[group],
                       label=f"raw {group}")
    for group in ("upper", "lower"):
        vals = [p for p in points if p["variant"] == "raw" and p["group"] == group]
        if len(vals) >= 3:
            x = np.array([p["inv_f2"] for p in vals])
            y = np.array([p["cos"] for p in vals])
            a, b = np.polyfit(x, y, 1)
            xx = np.linspace(x.min(), x.max(), 100)
            ax.plot(xx, a * xx + b, color=colors[group], lw=1.6)
    ax.axhline(0, color="#777", lw=0.8)
    ax.set_xlabel("1/f², с²")
    ax.set_ylabel("cos φ")
    ax.set_title("Сырая кромка: cos φ от 1/f²; 1T-удары", fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG / "raw_theory_cos_phase_freq.svg")
    fig.savefig(PIC / "raw_theory_cos_phase_freq.png", dpi=170)
    plt.close(fig)

    print("counts", json.dumps(counts, indent=1, ensure_ascii=False))
    print("OLS", json.dumps(ols_summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
