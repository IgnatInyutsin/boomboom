#!/usr/bin/env python3
"""ВСЕ тройки ударов (без отсева по q): period-doubling candidate map.

Для каждой тройки i,i+1,i+2 (movie04, есть t, T, phase_time):
  r1=dt1/T1, r2=dt2/T2, r_avg=(dt1+dt2)/(T1+T2)
  phase_repeat=|phi(i+2)-phi(i)|
  phase_alt=|phi(i+1)-phi(i)|
  phase candidate: repeat<10° и alt>20°.
  near_q: r_avg в пределах 0.1 от 0.5/1/2/4 и r1,r2 в [0.5q,1.5q].

Никакого отсева по q для графика: нанесены все тройки.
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
PHASE_REPEAT_TOL = 10.0
PHASE_ALT_MIN = 20.0
QS = (0.5, 1.0, 2.0, 4.0)
R_NEAR = 0.10
BAND_LO, BAND_HI = 0.5, 1.5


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
        if r.get("source") != "movie04":
            continue
        t, T, ph = (num(r.get("t_video")), num(r.get("T_video_s")),
                    num(r.get("phase_time_deg")))
        if not (all(math.isfinite(x) for x in (t, T, ph)) and T > 0):
            continue
        by_video[r["video"]].append((t, T, ph, r["impact_id"],
                                     int(r.get("used_main") == "1"),
                                     num(r.get("f_real_hz"))))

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
            near_q = bool(abs(r_avg - q) <= R_NEAR
                          and BAND_LO * q <= r1 <= BAND_HI * q
                          and BAND_LO * q <= r2 <= BAND_HI * q)
            rep = wrap(a[2], c[2])
            alt = wrap(a[2], b[2])
            cand = bool(rep < PHASE_REPEAT_TOL and alt > PHASE_ALT_MIN)
            vs = [vmap.get((v, x[3])) for x in (a, b, c)]
            v_alt = v_rep = float("nan")
            if all(x is not None and math.isfinite(x) for x in vs):
                v_alt = abs(vs[1] - vs[0])
                v_rep = abs(vs[2] - vs[0])
            triples.append({
                "video": v, "id_i": a[3], "id_i1": b[3], "id_i2": c[3],
                "t_i": a[0], "t_i1": b[0], "t_i2": c[0],
                "r1": r1, "r2": r2, "r_avg": r_avg, "q_nearest": q,
                "asym": r1 - r2,
                "phase_i": a[2], "phase_i1": b[2], "phase_i2": c[2],
                "phase_repeat": rep, "phase_alt": alt,
                "v_alt": v_alt, "v_repeat": v_rep,
                "used_all_three": int(a[4] and b[4] and c[4]),
                "phase_candidate": int(cand),
                "near_q": int(near_q),
                "period2_candidate": int(cand),
            })

    fields = ["video", "id_i", "id_i1", "id_i2", "t_i", "t_i1", "t_i2",
              "r1", "r2", "r_avg", "q_nearest", "asym",
              "phase_i", "phase_i1", "phase_i2",
              "phase_repeat", "phase_alt", "v_alt", "v_repeat",
              "used_all_three", "phase_candidate", "near_q",
              "period2_candidate"]
    with open(CAD / "period2_check_all_triples.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in triples:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float)
                            and math.isfinite(v) else v)
                        for k, v in r.items()})

    # frequencies order
    freqs = {}
    for v, rs in by_video.items():
        f = [x[5] for x in rs if math.isfinite(x[5])]
        freqs[v] = float(np.mean(f)) if f else float("inf")
    videos = sorted(by_video, key=lambda v: (freqs[v], int(v[5:])))

    cand = [r for r in triples if r["phase_candidate"]]
    near_cand = [r for r in cand if r["near_q"]]
    lx = np.log2(np.array([r["r_avg"] for r in triples], float))
    lx_c = np.log2(np.array([r["r_avg"] for r in cand], float))
    lx_n = np.log2(np.array([r["r_avg"] for r in near_cand], float))
    xlo, xhi = -2.5, 4.5  # 0.177 .. 22.6

    fig = plt.figure(figsize=(15.0, 12.0), dpi=DPI)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.9],
                          hspace=0.30, wspace=0.25)

    ax = fig.add_subplot(gs[0, 0])
    ax.scatter(lx, [r["phase_repeat"] for r in triples], s=10,
               color="#888888", alpha=0.35, edgecolor="none", zorder=2,
               label=f"все тройки, N={len(triples)}")
    ax.scatter(lx_c, [r["phase_repeat"] for r in cand], s=26,
               color="#e66101", alpha=0.9, edgecolor="none", zorder=3,
               label=f"phase candidate, N={len(cand)}")
    ax.scatter(lx_n, [r["phase_repeat"] for r in near_cand], s=50,
               facecolor="none", edgecolor="#b2182b", linewidth=1.0,
               zorder=4, label=f"near q, N={len(near_cand)}")
    for q in QS:
        ax.axvline(np.log2(q), color="#2166ac", linewidth=0.7,
                   linestyle=":")
    ax.axhline(PHASE_REPEAT_TOL, color="#555555", linewidth=0.8,
               linestyle="--")
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(0, 180)
    ax.set_xticks([np.log2(q) for q in (0.25, 0.5, 1, 2, 4, 8, 16)],
                  labels=["0.25", "0.5", "1", "2", "4", "8", "16"])
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("|φ(i+2) − φ(i)|, °")
    ax.set_title("Все тройки: возврат фазы", loc="left", fontsize=10.5)
    ax.grid(True, color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5, loc="upper right")

    ax = fig.add_subplot(gs[0, 1])
    ax.scatter(lx, [r["phase_alt"] for r in triples], s=10,
               color="#888888", alpha=0.35, edgecolor="none", zorder=2)
    ax.scatter(lx_c, [r["phase_alt"] for r in cand], s=26,
               color="#e66101", alpha=0.9, edgecolor="none", zorder=3)
    ax.scatter(lx_n, [r["phase_alt"] for r in near_cand], s=50,
               facecolor="none", edgecolor="#b2182b", linewidth=1.0, zorder=4)
    for q in QS:
        ax.axvline(np.log2(q), color="#2166ac", linewidth=0.7,
                   linestyle=":")
    ax.axhline(PHASE_ALT_MIN, color="#555555", linewidth=0.8,
               linestyle="--")
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(0, 180)
    ax.set_xticks([np.log2(q) for q in (0.25, 0.5, 1, 2, 4, 8, 16)],
                  labels=["0.25", "0.5", "1", "2", "4", "8", "16"])
    ax.set_xlabel("r_avg = (dt1+dt2)/(T1+T2)")
    ax.set_ylabel("|φ(i+1) − φ(i)|, °")
    ax.set_title("Все тройки: чередование фазы", loc="left", fontsize=10.5)
    ax.grid(True, color="#e0e0e0", linewidth=0.5)

    ax = fig.add_subplot(gs[1, 0])
    bins = np.linspace(xlo, xhi, 60)
    ax.hist(lx, bins=bins, color="#9ecae1", edgecolor="white",
            linewidth=0.3, label="все тройки")
    ax.hist(lx_c, bins=bins, color="#e66101", alpha=0.6,
            edgecolor="white", linewidth=0.3, label="phase candidate")
    for q in QS:
        ax.axvline(np.log2(q), color="#2166ac", linewidth=0.7,
                   linestyle=":")
    ax.set_xlim(xlo, xhi)
    ax.set_xticks([np.log2(q) for q in (0.25, 0.5, 1, 2, 4, 8, 16)],
                  labels=["0.25", "0.5", "1", "2", "4", "8", "16"])
    ax.set_xlabel("r_avg")
    ax.set_ylabel("число троек")
    ax.set_title("Распределение r_avg: все тройки", loc="left", fontsize=10.5)
    ax.grid(True, axis="y", color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5)

    ax = fig.add_subplot(gs[1, 1])
    x = np.arange(len(videos))
    w = 0.26
    allc = [sum(1 for r in triples if r["video"] == v) for v in videos]
    cc = [sum(1 for r in cand if r["video"] == v) for v in videos]
    nc = [sum(1 for r in near_cand if r["video"] == v) for v in videos]
    ax.bar(x - w, allc, width=w, color="#9ecae1", label="все тройки")
    ax.bar(x, cc, width=w, color="#e66101", label="phase candidate")
    ax.bar(x + w, nc, width=w, color="#b2182b", label="near q")
    ax.set_xticks(x)
    ax.set_xticklabels(videos, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("число троек")
    ax.set_title("По видео: все, phase candidate, near q", loc="left",
                 fontsize=10.5)
    ax.grid(True, axis="y", color="#e0e0e0", linewidth=0.5)
    ax.legend(fontsize=7.5)

    fig.suptitle("Все тройки ударов (без отсева по q): period-doubling "
                 "candidates = возврат фазы через один удар",
                 fontsize=13.0, y=0.98)
    fig.subplots_adjust(top=0.92, bottom=0.08, left=0.07, right=0.98,
                        wspace=0.25, hspace=0.35)
    fig.savefig(FIG / "period2_check_all_triples.svg")
    fig.savefig(PIC / "period2_check_all_triples.png")
    plt.close(fig)

    by_v = {}
    for v in videos:
        vt = [r for r in triples if r["video"] == v]
        by_v[v] = {
            "n_triples": len(vt),
            "n_phase_candidate": sum(r["phase_candidate"] for r in vt),
            "n_near_q": sum(r["near_q"] for r in vt),
            "f_mean": freqs[v],
        }
    summary = {
        "source": "stages/movie06/cad/all_points.csv + impact_map_v_before_phi.csv",
        "selection": "all movie04 triples with finite t, T, phase_time (used_main not required)",
        "n_triples": len(triples),
        "n_phase_candidate": len(cand),
        "n_near_q": len(near_cand),
        "n_used_all_three": sum(r["used_all_three"] for r in triples),
        "thresholds": {
            "phase_repeat_tol_deg": PHASE_REPEAT_TOL,
            "phase_alt_min_deg": PHASE_ALT_MIN,
            "r_near": R_NEAR,
            "band": [BAND_LO, BAND_HI],
        },
        "by_video": by_v,
        "checks": {
            "near_q_subset_phase": all(r["phase_candidate"] for r in near_cand),
            "all_13_videos": len(videos) == 13,
        },
    }
    (CAD / "period2_check_all_triples_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "period2_check_all_triples.svg",
              PIC / "period2_check_all_triples.png",
              CAD / "period2_check_all_triples.csv",
              CAD / "period2_check_all_triples_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps({k: summary[k] for k in
                      ("n_triples", "n_phase_candidate", "n_near_q",
                       "n_used_all_three")}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
