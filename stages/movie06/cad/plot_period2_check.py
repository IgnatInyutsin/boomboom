#!/usr/bin/env python3
"""Period-doubling через СРЕДНИЙ период за два удара.

Для тройки i,i+1,i+2:
  r1=dt1/T1, r2=dt2/T2
  r_avg=(dt1+dt2)/(T1+T2)
  q — ближайшее из 0.5,1,2,4, если |r_avg-q|<=0.10
  r1,r2 должны лежать в [0.5q,1.5q] (разрешаем асимметрию T-d, T+d)
  period2: |phi(i+2)-phi(i)| <= 10° и |phi(i+1)-phi(i)| >= 20°
  velocity confirmed: |v(i+2)-v(i)|<=0.15 и |v(i+1)-v(i)|>=0.20
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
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
ALL_POINTS = CAD / "all_points.csv"
IMPACT_MAP = CAD / "impact_map_v_before_phi.csv"
DPI = 200
R_AVG_TOL = 0.10
BAND_LO, BAND_HI = 0.5, 1.5
PHASE_REPEAT_TOL = 10.0
PHASE_ALT_MIN = 20.0
V_REPEAT_TOL = 0.15
V_ALT_MIN = 0.20
QS = (0.5, 1.0, 2.0, 4.0)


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


def wrap(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def main() -> None:
    vmap = {}
    for r in csv.DictReader(open(IMPACT_MAP, encoding="utf-8")):
        v = num(r.get("v_before_real_m_s"))
        if math.isfinite(v):
            vmap[(r["video"], r["impact_id"])] = v
    by_video = defaultdict(list)
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8")):
        if r.get("source") != "movie04" or r.get("used_main") != "1":
            continue
        t, T, ph = (num(r.get("t_video")), num(r.get("T_video_s")),
                    num(r.get("phase_time_deg")))
        f = num(r.get("f_real_hz"))
        if all(math.isfinite(x) for x in (t, T, ph)) and T > 0:
            by_video[r["video"]].append((t, T, ph, r["impact_id"], f))

    triples = []
    for v, rs in by_video.items():
        rs.sort(key=lambda x: x[0])
        for a, b, c in zip(rs, rs[1:], rs[2:]):
            dt1, dt2 = b[0] - a[0], c[0] - b[0]
            T1 = 0.5 * (a[1] + b[1])
            T2 = 0.5 * (b[1] + c[1])
            r1, r2 = dt1 / T1, dt2 / T2
            r_avg = (dt1 + dt2) / (T1 + T2)
            q = min(QS, key=lambda z: abs(r_avg - z))
            in_mode = abs(r_avg - q) <= R_AVG_TOL
            band = all(BAND_LO * q <= r <= BAND_HI * q for r in (r1, r2))
            if not (in_mode and band):
                continue
            rep = wrap(a[2], c[2])
            alt = wrap(a[2], b[2])
            pd = bool(rep < PHASE_REPEAT_TOL and alt > PHASE_ALT_MIN)
            vs = [vmap.get((v, x[3])) for x in (a, b, c)]
            v_alt = v_rep = float("nan")
            vpd = 0
            if all(x is not None and math.isfinite(x) for x in vs):
                v_alt = abs(vs[1] - vs[0])
                v_rep = abs(vs[2] - vs[0])
                vpd = int(pd and v_rep <= V_REPEAT_TOL and v_alt >= V_ALT_MIN)
            triples.append({
                "video": v, "id_i": a[3], "id_i1": b[3], "id_i2": c[3],
                "t_i": a[0], "t_i1": b[0], "t_i2": c[0],
                "r1": r1, "r2": r2, "r_avg": r_avg, "q": q,
                "asym": r1 - r2,
                "phase_i": a[2], "phase_i1": b[2], "phase_i2": c[2],
                "phase_repeat": rep, "phase_alt": alt,
                "v_alt": v_alt, "v_repeat": v_rep,
                "is_period2": int(pd), "is_velocity_period2": vpd,
            })

    fields = ["video", "id_i", "id_i1", "id_i2", "t_i", "t_i1", "t_i2",
              "r1", "r2", "r_avg", "q", "asym",
              "phase_i", "phase_i1", "phase_i2",
              "phase_repeat", "phase_alt", "v_alt", "v_repeat",
              "is_period2", "is_velocity_period2"]
    with open(CAD / "period2_check_triples.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in triples:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float)
                            and math.isfinite(v) else v)
                        for k, v in r.items()})

    # frequencies
    freqs = {}
    for v, rs in by_video.items():
        f = [x[4] for x in rs if math.isfinite(x[4])]
        freqs[v] = float(np.mean(f)) if f else float("inf")
    videos = sorted(by_video, key=lambda v: (freqs[v], int(v[5:])))

    pd = [r for r in triples if r["is_period2"]]
    vpd = [r for r in triples if r["is_velocity_period2"]]
    q_tot = {q: sum(1 for r in triples if r["q"] == q) for q in QS}
    q_pd = {q: sum(1 for r in pd if r["q"] == q) for q in QS}
    q_vpd = {q: sum(1 for r in vpd if r["q"] == q) for q in QS}

    fig = plt.figure(figsize=(15.0, 11.0), dpi=DPI)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0],
                          hspace=0.32, wspace=0.25)

    ax = fig.add_subplot(gs[0, 0])
    base = [r for r in triples if not r["is_period2"]]
    ax.scatter([r["r_avg"] for r in base], [r["phase_repeat"] for r in base],
               s=22, c=[r["phase_alt"] for r in base], cmap="viridis",
               vmin=0, vmax=180, alpha=0.7, edgecolor="none", zorder=2)
    ax.scatter([r["r_avg"] for r in pd], [r["phase_repeat"] for r in pd],
               s=58, facecolor="none", edgecolor="#d62728", linewidth=1.4,
               zorder=4, label="period-2")
    for q in QS:
        ax.axvline(q, color="#999999", linewidth=0.7, linestyle=":")
    ax.axhline(PHASE_REPEAT_TOL, color="#999999", linewidth=0.8, linestyle="--")
    ax.set_xlim(0, 4.5)
    ax.set_ylim(0, 180)
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("|φ(i+2) − φ(i)|, °")
    ax.set_title("Средний период и возврат фазы", loc="left", fontsize=10.5)
    ax.grid(True, color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=8)

    ax = fig.add_subplot(gs[0, 1])
    ax.scatter([r["r_avg"] for r in base], [r["phase_alt"] for r in base],
               s=22, c=[r["phase_repeat"] for r in base], cmap="magma",
               vmin=0, vmax=180, alpha=0.7, edgecolor="none", zorder=2)
    ax.scatter([r["r_avg"] for r in pd], [r["phase_alt"] for r in pd],
               s=58, facecolor="none", edgecolor="#d62728", linewidth=1.4,
               zorder=4, label="period-2")
    for q in QS:
        ax.axvline(q, color="#999999", linewidth=0.7, linestyle=":")
    ax.axhline(PHASE_ALT_MIN, color="#999999", linewidth=0.8, linestyle="--")
    ax.set_xlim(0, 4.5)
    ax.set_ylim(0, 180)
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("|φ(i+1) − φ(i)|, °")
    ax.set_title("Средний период и чередование фазы", loc="left", fontsize=10.5)
    ax.grid(True, color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=8)

    # totals by q
    ax = fig.add_subplot(gs[1, 0])
    x = np.arange(len(QS))
    w = 0.26
    ax.bar(x - w, [q_tot[q] for q in QS], width=w, color="#9ecae1",
           label="все тройки q")
    ax.bar(x, [q_pd[q] for q in QS], width=w, color="#e66101",
           label="period-2 (phase)")
    ax.bar(x + w, [q_vpd[q] for q in QS], width=w, color="#d62728",
           label="period-2 (phase+velocity)")
    for i, q in enumerate(QS):
        for off, val in ((-w, q_tot[q]), (0, q_pd[q]), (w, q_vpd[q])):
            ax.text(i + off, val + 0.2, str(val), ha="center",
                    va="bottom", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{q:g}T" for q in QS])
    ax.set_xlabel("базовый режим q")
    ax.set_ylabel("число троек")
    ax.set_title("Счётчики по базовому периоду", loc="left", fontsize=10.5)
    ax.grid(True, axis="y", color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5)

    # by video
    ax = fig.add_subplot(gs[1, 1])
    x = np.arange(len(videos))
    bottom = np.zeros(len(videos), int)
    colors = {0.5: "#bdbdbd", 1.0: "#e66101", 2.0: "#2ca02c", 4.0: "#9467bd"}
    for q in QS:
        vals = np.array([sum(1 for r in pd if r["video"] == v and r["q"] == q)
                        for v in videos])
        ax.bar(x, vals, bottom=bottom, color=colors[q], width=0.65,
               label=f"{q:g}T")
        bottom += vals
    ax.set_xticks(x)
    ax.set_xticklabels(videos, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("period-2 тройки")
    ax.set_title("period-2 по видео и базовому q", loc="left", fontsize=10.5)
    ax.grid(True, axis="y", color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5)

    fig.suptitle("Period-doubling через средний период: разрешена асимметрия "
                 "T−δ, T+δ; q=0.5, 1, 2, 4", fontsize=13.0, y=0.98)
    fig.subplots_adjust(top=0.92, bottom=0.08, left=0.07, right=0.98,
                        wspace=0.25, hspace=0.35)
    fig.savefig(FIG / "period2_check.svg")
    fig.savefig(PIC / "period2_check.png")
    plt.close(fig)

    by_v = {}
    for v in videos:
        vt = [r for r in triples if r["video"] == v]
        by_v[v] = {
            "n_triples": len(vt),
            "q_counts": {f"{q:g}": q_tot[q] for q in QS},
            "period2_by_q": {f"{q:g}": sum(1 for r in pd
                                          if r["video"] == v and r["q"] == q)
                            for q in QS},
            "velocity_period2_by_q": {
                f"{q:g}": sum(1 for r in vpd
                              if r["video"] == v and r["q"] == q)
                for q in QS},
            "f_mean": freqs[v],
        }
    summary = {
        "source": "stages/movie06/cad/all_points.csv + impact_map_v_before_phi.csv",
        "method": "r_avg=(dt1+dt2)/(T1+T2); q nearest 0.5/1/2/4; r1,r2 in [0.5q,1.5q]; phase repeat<10, alt>20",
        "thresholds": {
            "r_avg_tol": R_AVG_TOL,
            "band": [BAND_LO, BAND_HI],
            "phase_repeat_tol_deg": PHASE_REPEAT_TOL,
            "phase_alt_min_deg": PHASE_ALT_MIN,
            "v_repeat_tol_m_s": V_REPEAT_TOL,
            "v_alt_min_m_s": V_ALT_MIN,
        },
        "totals": {
            "triples": len(triples),
            "q_counts": {f"{q:g}": q_tot[q] for q in QS},
            "period2_by_q": {f"{q:g}": q_pd[q] for q in QS},
            "velocity_period2_by_q": {f"{q:g}": q_vpd[q] for q in QS},
            "period2_total": len(pd),
            "velocity_period2_total": len(vpd),
        },
        "by_video": by_v,
        "checks": {
            "period2_all_have_q": all(r["q"] in QS for r in pd),
            "velocity_subset_period2": all(r["is_period2"] for r in vpd),
        },
    }
    (CAD / "period2_check_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "period2_check.svg", PIC / "period2_check.png",
              CAD / "period2_check_triples.csv",
              CAD / "period2_check_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary["totals"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
