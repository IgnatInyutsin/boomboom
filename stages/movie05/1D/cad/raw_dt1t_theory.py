#!/usr/bin/env python3
"""1T-фильтр по ΔT/T на СЫРЫХ данных, без сборки серий.

Для всех ударов movie04:
- фаза и f=16/T пересчитываются по сырым переходам;
- для соседних ударов ratio = Δt / T_avg;
- удар считается 1T, если хотя бы один соседний интервал имеет
  |ratio−1| <= 0.10 (вариант any), отдельно считается вариант both.

Затем:
  x = 1/f², y = cos φ
  near-zero: |φ|<=30° или φ>=330°, f<8.6 — не входят в МО
  upper/lower по знаку cos φ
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

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
ROOT = STAGE.parents[1]
MOVIE04 = ROOT / "movie04"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
VIDEOS = tuple(f"video{i}" for i in range(1, 14))
sys.path.insert(0, str(HERE))
import raw_theory_check as rt  # noqa: E402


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


def near_zero(phi: float, f: float) -> bool:
    return np.isfinite(phi) and np.isfinite(f) and (
        abs(phi) <= 30.0 or abs(phi) >= 330.0) and f < 8.6


def fit(points: list[dict], group: str, flag: str) -> dict:
    vals = [p for p in points if p["group"] == group and p[flag] and p["used"]]
    if len(vals) < 3:
        return dict(n=len(vals))
    x = np.array([p["inv_f2"] for p in vals], float)
    y = np.array([p["cos"] for p in vals], float)
    a, b = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    return dict(n=len(vals), a=float(a), b=float(b), r=r, r2=r * r)


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    all_points = []
    per_video = {}
    for v in VIDEOS:
        t, z, source = rt.load_series(v)
        imp_rows = read_csv(MOVIE04 / v / "cad" / "impacts.csv")
        imp = []
        for r in imp_rows:
            tv = num(r.get("t_video"))
            if np.isfinite(tv):
                imp.append(dict(impact_id=str(r.get("id", "")), t=tv))
        imp.sort(key=lambda r: r["t"])
        try:
            s = json.loads((MOVIE04 / v / "cad" / "summary.json")
                           .read_text(encoding="utf-8"))
            period = float(s.get("table_period_s", 1.7))
        except Exception:
            period = 1.7
        imp_t = np.array([r["t"] for r in imp], float)
        active = (t >= float(np.min(imp_t))) & (t <= float(np.max(imp_t)))
        cr = rt.crossings(t[active], z[active], period)
        rows = []
        for r in imp:
            ph, f = rt.phase_f_at(cr, r["t"])
            if not (np.isfinite(ph) and np.isfinite(f) and f > 0):
                continue
            rows.append(dict(impact_id=r["impact_id"], t=r["t"],
                             phase=ph, f=f))
        # Δt/T по соседним
        for k in range(len(rows)):
            rows[k]["ratio_prev"] = float("nan")
            rows[k]["ratio_next"] = float("nan")
            rows[k]["one_side"] = False
            rows[k]["both"] = False
        for k in range(len(rows) - 1):
            dt = rows[k + 1]["t"] - rows[k]["t"]
            Tavg = 0.5 * (16.0 / rows[k]["f"] + 16.0 / rows[k + 1]["f"])
            ratio = dt / Tavg if Tavg > 0 else float("nan")
            rows[k]["ratio_next"] = ratio
            rows[k + 1]["ratio_prev"] = ratio
            if np.isfinite(ratio) and abs(ratio - 1.0) <= 0.10:
                rows[k]["one_side"] = True
                rows[k + 1]["one_side"] = True
        for k in range(len(rows)):
            if k == 0:
                rows[k]["both"] = rows[k]["one_side"] and np.isfinite(
                    rows[k]["ratio_next"]) and abs(rows[k]["ratio_next"] - 1) <= 0.10
            elif k == len(rows) - 1:
                rows[k]["both"] = rows[k]["one_side"] and np.isfinite(
                    rows[k]["ratio_prev"]) and abs(rows[k]["ratio_prev"] - 1) <= 0.10
            else:
                rows[k]["both"] = (np.isfinite(rows[k]["ratio_prev"])
                                   and np.isfinite(rows[k]["ratio_next"])
                                   and abs(rows[k]["ratio_prev"] - 1) <= 0.10
                                   and abs(rows[k]["ratio_next"] - 1) <= 0.10)
        for r in rows:
            y = float(math.cos(math.radians(r["phase"])))
            group = "near_zero" if near_zero(r["phase"], r["f"]) else (
                "upper" if y >= 0 else "lower")
            r.update(video=v, source=source, inv_f2=1.0 / (r["f"] ** 2),
                     cos=y, group=group, used=group != "near_zero")
            all_points.append(r)
        per_video[v] = dict(source=source, impacts=len(imp), valid=len(rows),
                            one_side=sum(r["one_side"] for r in rows),
                            both=sum(r["both"] for r in rows))

    # OLS варианты
    ols = {}
    for mode in ("one_side", "both"):
        pts = [p for p in all_points if p[mode]]
        ols[mode] = dict(
            n=len(pts),
            near_zero=sum(p["group"] == "near_zero" for p in pts),
            upper=fit(pts, "upper", mode),
            lower=fit(pts, "lower", mode),
            groups={g: sum(p["group"] == g for p in pts)
                    for g in ("upper", "lower", "near_zero")},
        )

    fields = ["video", "source", "impact_id", "t", "phase", "f",
              "ratio_prev", "ratio_next", "one_side", "both",
              "inv_f2", "cos", "group", "used"]
    with open(STAGE / "cad" / "raw_dt1t_points.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in all_points:
            w.writerow({k: (f"{p[k]:.8f}" if isinstance(p[k], float)
                            and np.isfinite(p[k]) else
                            (int(p[k]) if isinstance(p[k], (bool, np.bool_))
                             else p[k])) for k in fields})

    summary = dict(
        method=dict(
            source="movie04 raw table.csv/edge_line.csv",
            filter="ratio=dt/T_avg; |ratio-1|<=0.10",
            one_side="impact has at least one 1T neighbor interval",
            both="both adjacent intervals are 1T (endpoints need existing side)",
            near_zero="|phi|<=30 or >=330, f<8.6 excluded from OLS",
        ),
        per_video=per_video,
        ols=ols,
    )
    (STAGE / "cad" / "raw_dt1t_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    colors = {"upper": "#1f77b4", "lower": "#d62728", "near_zero": "#ff7f0e"}

    def make_plot(flag: str, title: str, stem: str) -> None:
        fig, ax = plt.subplots(figsize=(10, 6.5))
        for g in ("upper", "lower", "near_zero"):
            sub = [p for p in all_points if p[flag] and p["group"] == g]
            if sub:
                ax.scatter([p["inv_f2"] for p in sub], [p["cos"] for p in sub],
                           s=18, alpha=0.7, color=colors[g], label=f"1T {g}")
        for g in ("upper", "lower"):
            sub = [p for p in all_points if p[flag] and p["group"] == g and p["used"]]
            if len(sub) >= 3:
                x = np.array([p["inv_f2"] for p in sub])
                y = np.array([p["cos"] for p in sub])
                a, b = np.polyfit(x, y, 1)
                xx = np.linspace(x.min(), x.max(), 100)
                ax.plot(xx, a * xx + b, color=colors[g], lw=1.7)
        ax.axhline(0, color="#777", lw=0.8)
        ax.set_xlabel("1/f², с²")
        ax.set_ylabel("cos φ")
        ax.set_title(title, fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(FIG / f"{stem}.svg")
        fig.savefig(PIC / f"{stem}.png", dpi=170)
        plt.close(fig)

    make_plot("one_side", "Сырые 1T-удары (one_side): cos φ от 1/f²",
              "raw_dt1t_cos_phase_freq")
    make_plot("both", "Сырые 1T-удары (both): cos φ от 1/f²",
              "raw_dt1t_cos_phase_freq_both")

    print("per-video:", json.dumps(per_video, indent=1, ensure_ascii=False))
    print("OLS:", json.dumps(ols, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
