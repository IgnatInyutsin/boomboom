#!/usr/bin/env python3
"""Сырая кромка vs отфильтрованная: форма стола для video9…video13.

Сравниваются:
  raw      — stages/movie04/videoN/cad/edge_line.csv (до band-pass)
  filtered — stages/movie04/videoN/cad/table.csv (после band-pass/low-pass)

Для обоих вариантов одинаковый анализ:
  detrend -> переходы вверх -> циклы -> синус-фит в каждом цикле
  RMS/A1, THD, R2.

Дополнительно: фаза удара по сырым переходам против сохранённой
phase_deg в measurements.csv.

Только чтение movie04; запись в stages/movie05/1D.
"""
from __future__ import annotations

import csv
import json
import math
import sys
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
sys.path.insert(0, str(HERE))
import table_harmonics as th  # noqa: E402

VIDEOS = tuple(f"video{i}" for i in range(9, 14))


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


def load_series(video: str, name: str) -> tuple[np.ndarray, np.ndarray]:
    p = MOVIE04 / video / "cad" / name
    rows = read_csv(p)
    t = np.array([num(r.get("t")) for r in rows], float)
    y = np.array([num(r.get("y")) for r in rows], float)
    keep = np.isfinite(t) & np.isfinite(y)
    return t[keep], -y[keep]  # z = -y; scale/offset not needed for shape


def load_times(video: str) -> np.ndarray:
    p = MOVIE04 / video / "cad" / "impacts.csv"
    rows = read_csv(p)
    t = np.array([num(r.get("t_video")) for r in rows], float)
    return t[np.isfinite(t)]


def load_impact_phases(video: str) -> dict[str, tuple[float, float]]:
    p = MOVIE04 / video / "cad" / "measurements.csv"
    out = {}
    for r in read_csv(p):
        if r.get("row_type") != "impact":
            continue
        tv = num(r.get("t_video"))
        ph = num(r.get("phase_deg"))
        if np.isfinite(tv) and np.isfinite(ph):
            out[str(r.get("impact_id", ""))] = (tv, ph)
    return out


def cycles(t: np.ndarray, z: np.ndarray, period: float) -> list[dict]:
    if len(t) < 20:
        return []
    fps = 1.0 / float(np.median(np.diff(t)))
    win = int(round(2.2 * period * fps))
    win += (win % 2 == 0)
    win = max(7, min(win, len(z) - (1 - len(z) % 2)))
    if win % 2 == 0:
        win -= 1
    if win < 7 or win >= len(z):
        return []
    zd = z - savgol_filter(z, win, 2, mode="interp")
    cross = []
    for i in range(1, len(zd)):
        if zd[i - 1] < 0 <= zd[i] and zd[i] != zd[i - 1]:
            cross.append(t[i - 1] - zd[i - 1] * (t[i] - t[i - 1])
                         / (zd[i] - zd[i - 1]))
    out = []
    for a, b in zip(cross[:-1], cross[1:]):
        dur = b - a
        if not (0.5 * period <= dur <= 2.0 * period):
            continue
        sel = (t >= a) & (t < b)
        if sel.sum() < 12:
            continue
        ph = 360.0 * (t[sel] - a) / dur
        s = th.fit_cycle(ph, z[sel])
        if not s:
            continue
        s.update(t0=float(a), t1=float(b), duration=float(dur))
        out.append(s)
    return out


def phase_at(cross: np.ndarray, t: float) -> float:
    if len(cross) < 2:
        return float("nan")
    k = np.searchsorted(cross, t) - 1
    if k < 0 or k >= len(cross) - 1:
        return float("nan")
    a, b = cross[k], cross[k + 1]
    return float(360.0 * (t - a) / (b - a))


def raw_crossings(t: np.ndarray, z: np.ndarray, period: float) -> np.ndarray:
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
    cross = []
    for i in range(1, len(zd)):
        if zd[i - 1] < 0 <= zd[i] and zd[i] != zd[i - 1]:
            cross.append(t[i - 1] - zd[i - 1] * (t[i] - t[i - 1])
                         / (zd[i] - zd[i - 1]))
    return np.array(cross)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    rows = []
    phase_rows = []
    plot = {}
    for v in VIDEOS:
        try:
            summary = json.loads((MOVIE04 / v / "cad" / "summary.json")
                                 .read_text(encoding="utf-8"))
            period = float(summary.get("table_period_s", 1.7))
        except Exception:
            period = 1.7
        imp = load_times(v)
        t_lo, t_hi = (float(np.min(imp)), float(np.max(imp))) if len(imp) else (-np.inf, np.inf)

        raw = load_series(v, "edge_line.csv")
        filt = load_series(v, "table.csv")
        for name, (t, z) in (("raw", raw), ("filtered", filt)):
            sel = (t >= t_lo) & (t <= t_hi)
            t, z = t[sel], z[sel]
            cy = cycles(t, z, period)
            vals = [c for c in cy if np.isfinite(c.get("rms_rel", np.nan))]
            if not vals:
                continue
            med = lambda k: float(np.median(
                [c[k] for c in vals if np.isfinite(c.get(k, np.nan))]))
            rows.append(dict(
                video=v, variant=name, n_cycles=len(vals),
                rms_rel=med("rms_rel"), thd=med("thd"),
                max_rel=med("max_rel"), r2=med("r2"),
                h2=med("h2"), h3=med("h3"), h4=med("h4"),
            ))
            plot[(v, name)] = vals

        # phase check: raw crossings vs stored impact phase
        t, z = raw
        sel = (t >= t_lo) & (t <= t_hi)
        t, z = t[sel], z[sel]
        cross = raw_crossings(t, z, period)
        stored = load_impact_phases(v)
        for key, (tv, ph0) in stored.items():
            if tv < t_lo or tv > t_hi:
                continue
            phr = phase_at(cross, tv)
            if np.isfinite(phr) and np.isfinite(ph0):
                d = (phr - ph0 + 180.0) % 360.0 - 180.0
                phase_rows.append(dict(video=v, impact_id=key, t_video=tv,
                                       phase_raw=phr, phase_stored=ph0, diff=d))

    fields = ["video", "variant", "n_cycles", "rms_rel", "thd", "max_rel",
              "r2", "h2", "h3", "h4"]
    with open(STAGE / "cad" / "raw_edge_audit.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.8f}" if isinstance(r.get(k), float)
                            and np.isfinite(r[k]) else r.get(k, ""))
                        for k in fields})
    with open(STAGE / "cad" / "raw_edge_phase_check.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["video", "impact_id", "t_video",
                                           "phase_raw", "phase_stored", "diff"])
        w.writeheader()
        w.writerows(phase_rows)

    by = {}
    for r in rows:
        by.setdefault(r["video"], {})[r["variant"]] = r
    summary = dict(
        method=dict(
            raw="movie04/videoN/cad/edge_line.csv before band-pass/SG",
            filtered="movie04/videoN/cad/table.csv after processing",
            cycles="detrend SavGol 2.2T -> upward crossings -> per-cycle sine fit",
            metrics="median per-cycle RMS/A1, THD, R2",
        ),
        by_video=by,
        phase_check=dict(
            n=len(phase_rows),
            median_abs_diff=float(np.median([abs(r["diff"]) for r in phase_rows]))
            if phase_rows else None,
            q25_abs_diff=float(np.percentile([abs(r["diff"]) for r in phase_rows], 25))
            if phase_rows else None,
            q75_abs_diff=float(np.percentile([abs(r["diff"]) for r in phase_rows], 75))
            if phase_rows else None,
            n_abs_gt_30=sum(abs(r["diff"]) > 30 for r in phase_rows),
            max_abs_diff=float(np.max([abs(r["diff"]) for r in phase_rows]))
            if phase_rows else None,
        ),
    )
    (STAGE / "cad" / "raw_edge_audit_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    # plot: raw vs filtered RMS/A1
    vids = list(VIDEOS)
    x = np.arange(len(vids))
    fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    for ax, key, title in ((axes[0], "rms_rel", "RMS/A1"),
                           (axes[1], "thd", "THD")):
        rawv = [by.get(v, {}).get("raw", {}).get(key, np.nan) for v in vids]
        filv = [by.get(v, {}).get("filtered", {}).get(key, np.nan) for v in vids]
        ax.bar(x - 0.18, rawv, width=0.34, color="#d62728", label="raw edge_line")
        ax.bar(x + 0.18, filv, width=0.34, color="#4c72b0", label="filtered table")
        ax.set_ylabel(title)
        ax.set_title(f"{title}: сырая vs отфильтрованная кромка", fontsize=10)
        ax.grid(True, axis="y", alpha=0.3)
        ax.legend(fontsize=8)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(vids)
    axes[1].set_xlabel("видео")
    fig.suptitle("Влияние band-pass на форму кромки (video9…video13)", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(FIG / "raw_edge_audit.svg")
    fig.savefig(PIC / "raw_edge_audit.png", dpi=170)
    plt.close(fig)

    print("video variant cycles rms_rel thd r2")
    for r in rows:
        print(f"{r['video']} {r['variant']:9s} {r['n_cycles']:4d} "
              f"{r['rms_rel']:.4f} {r['thd']:.4f} {r['r2']:.4f}")
    print("phase check:", summary["phase_check"])


if __name__ == "__main__":
    main()
