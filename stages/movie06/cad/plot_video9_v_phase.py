#!/usr/bin/env python3
"""video9: дискретная ломаная v_ball_pre от фазы удара.

Точки — удары, соседние по времени удары соединены линией.
Скорость — перед ударом, реальное время, м/с (v<0 — вниз).
Линия рвётся при переходе фазы через 0/360, большом временном разрыве
или отсутствии скорости.

Вход:
  stages/movie04/video9/cad/impacts.csv
  stages/movie04/video9/cad/measurements.csv
  stages/movie05/e_recalc_all/all_impacts.csv
  stages/movie06/cad/all_points.csv

Выход:
  fig/video9_v_pre_vs_phase_polyline.svg
  pic/video9_v_pre_vs_phase_polyline.png
  cad/video9_v_pre_vs_phase_polyline.csv
  cad/video9_v_pre_vs_phase_polyline_summary.json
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

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
STAGES = STAGE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
VIDEO = STAGES / "movie04" / "video9"
IMPACTS = VIDEO / "cad" / "impacts.csv"
MEAS = VIDEO / "cad" / "measurements.csv"
E_RECALC = STAGES / "movie05" / "e_recalc_all" / "all_impacts.csv"
ALL_POINTS = CAD / "all_points.csv"
K = 16.0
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


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def load_phases() -> dict[str, dict]:
    out = {}
    for r in read_csv(ALL_POINTS):
        if r.get("video") != "video9":
            continue
        out[str(r["impact_id"]).strip()] = {
            "phase_time": num(r.get("phase_time_deg")),
            "phase_height": num(r.get("phase_deg")),
            "one_t": int(num(r.get("one_t_main")) == 1),
        }
    return out


def load_erecalc() -> dict[str, float]:
    out = {}
    for r in read_csv(E_RECALC):
        if r.get("video") != "video9":
            continue
        v = num(r.get("v_ball_pre_video"))
        if math.isfinite(v):
            out[str(r.get("id", "")).strip()] = v
    return out


def load_frames() -> tuple[np.ndarray, np.ndarray]:
    rows = [r for r in read_csv(MEAS) if r.get("row_type") == "frame"]
    t, z = [], []
    for r in rows:
        if str(r.get("valid_ball", "")).strip() not in ("1", ""):
            continue
        tv = num(r.get("t_video"))
        zv = num(r.get("z_ball_bottom_mm"))
        if math.isfinite(tv) and math.isfinite(zv):
            t.append(tv)
            z.append(zv)
    return np.array(t, float), np.array(z, float)


def extrapolate(t: float, tf: np.ndarray, zf: np.ndarray) -> tuple[float, str]:
    """Скорость перед ударом по локальной параболе/прямой."""
    for window, label in ((0.55, "parabola"), (0.25, "linear")):
        sel = (tf >= t - window) & (tf <= t - 0.02)
        if sel.sum() < 4:
            continue
        tt = tf[sel]
        zz = zf[sel]
        deg = 2 if label == "parabola" and len(tt) >= 6 else 1
        coef = np.polyfit(tt - t, zz, deg)
        v = float(np.polyval(np.polyder(coef), 0.0))
        if math.isfinite(v) and abs(v) < 3000.0:
            return v, label
    return float("nan"), "missing"


def main() -> None:
    phases = load_phases()
    erecalc = load_erecalc()
    tf, zf = load_frames()
    impacts = read_csv(IMPACTS)
    points = []
    for r in impacts:
        iid = str(r.get("id", "")).strip()
        t = num(r.get("t_video"))
        if not math.isfinite(t):
            continue
        ph = phases.get(iid, {})
        phase = ph.get("phase_time", float("nan"))
        phase_h = ph.get("phase_height", float("nan"))
        one_t = ph.get("one_t", 0)
        v_video = num(r.get("v_ball_pre"))
        source = "direct"
        if not math.isfinite(v_video):
            if iid in erecalc:
                v_video = erecalc[iid]
                source = "e_recalc"
            else:
                v_video, source = extrapolate(t, tf, zf)
        points.append({
            "id": iid,
            "t_video": t,
            "t_real": t / K,
            "phase_time": phase,
            "phase_height": phase_h,
            "v_video": v_video,
            "v_real_m_s": v_video * K / 1000.0 if math.isfinite(v_video) else float("nan"),
            "source": source,
            "extrapolated": int(source in ("parabola", "linear")),
            "one_t": one_t,
        })
    points.sort(key=lambda p: p["t_video"])

    # Соединяем соседние удары, если есть фаза/скорость, нет wrap и нет
    # большого временного разрыва.
    dts = np.array([points[i + 1]["t_video"] - points[i]["t_video"]
                    for i in range(len(points) - 1)], float)
    med_dt = float(np.median(dts[dts > 0])) if np.any(dts > 0) else 1.0
    gap_limit = 3.0 * med_dt
    segment = 0
    breaks = {"wrap": 0, "gap": 0, "missing": 0, "start": 0}
    for i, p in enumerate(points):
        p["segment_id"] = segment
        p["connected_to_next"] = 0
        p["break_reason"] = ""
        if i == len(points) - 1:
            p["break_reason"] = "end"
            continue
        q = points[i + 1]
        dt = q["t_video"] - p["t_video"]
        dphi = abs((q["phase_time"] - p["phase_time"] + 180.0) % 360.0 - 180.0) \
            if math.isfinite(p["phase_time"]) and math.isfinite(q["phase_time"]) else float("nan")
        reason = ""
        if not (math.isfinite(p["phase_time"]) and math.isfinite(q["phase_time"])
                and math.isfinite(p["v_real_m_s"]) and math.isfinite(q["v_real_m_s"])):
            reason = "missing"
        elif not math.isfinite(dphi) or dphi >= 180.0:
            reason = "wrap"
        elif dt > gap_limit:
            reason = "gap"
        if reason:
            p["break_reason"] = reason
            breaks[reason] = breaks.get(reason, 0) + 1
            segment += 1
        else:
            p["connected_to_next"] = 1

    # CSV
    fields = ["id", "t_video", "t_real", "phase_time", "phase_height",
              "v_video", "v_real_m_s", "source", "extrapolated", "one_t",
              "segment_id", "connected_to_next", "break_reason"]
    with open(CAD / "video9_v_pre_vs_phase_polyline.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in points:
            out = {}
            for k in fields:
                v = p.get(k, "")
                out[k] = f"{v:.6f}" if isinstance(v, float) else v
            w.writerow(out)

    # График
    fig, ax = plt.subplots(figsize=(11.5, 7.2), dpi=DPI)
    # сегменты
    for s in sorted({p["segment_id"] for p in points}):
        seg = [p for p in points if p["segment_id"] == s and math.isfinite(p["v_real_m_s"])]
        if len(seg) >= 2:
            ax.plot([p["phase_time"] for p in seg], [p["v_real_m_s"] for p in seg],
                    color="#777777", linewidth=1.0, alpha=0.55, zorder=2)
    direct = [p for p in points if p["extrapolated"] == 0 and math.isfinite(p["v_real_m_s"])]
    extra = [p for p in points if p["extrapolated"] == 1 and math.isfinite(p["v_real_m_s"])]
    one = [p for p in direct if p["one_t"] == 1]
    ax.scatter([p["phase_time"] for p in direct], [p["v_real_m_s"] for p in direct],
               s=34, color="#1f4e79", edgecolor="white", linewidth=0.35,
               alpha=0.85, zorder=3, label="v до удара")
    ax.scatter([p["phase_time"] for p in one], [p["v_real_m_s"] for p in one],
               s=52, facecolor="none", edgecolor="#e66101", linewidth=1.2,
               zorder=4, label="1T")
    if extra:
        ax.scatter([p["phase_time"] for p in extra], [p["v_real_m_s"] for p in extra],
                   s=60, marker="x", color="#d62728", linewidth=1.5,
                   zorder=5, label="экстраполяция")
    ax.axhline(0.0, color="#999999", linewidth=0.7)
    ax.set_xlim(0, 360)
    ax.set_xticks(np.arange(0, 361, 45))
    ax.set_xlabel("φ, ° (время-фаза удара)")
    ax.set_ylabel("v_ball_pre, м/с (реальное время; v<0 — вниз)")
    ax.set_title("video9: скорость шарика перед ударом от фазы; "
                 "соседние удары соединены", loc="left", fontsize=11.5)
    ax.grid(True, color="#d8d8d8", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper right", fontsize=8.5, frameon=True, framealpha=0.92)
    txt = (f"N = {len([p for p in points if math.isfinite(p['v_real_m_s'])])}\n"
           f"сегментов = {segment + 1}\n"
           f"разрывы: wrap={breaks['wrap']}, gap={breaks['gap']}, "
           f"missing={breaks['missing']}")
    ax.text(0.015, 0.975, txt, transform=ax.transAxes, ha="left", va="top",
            fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    fig.tight_layout()
    fig.savefig(FIG / "video9_v_pre_vs_phase_polyline.svg")
    fig.savefig(PIC / "video9_v_pre_vs_phase_polyline.png")
    plt.close(fig)

    sources = {}
    for p in points:
        sources[p["source"]] = sources.get(p["source"], 0) + 1
    vals = [p["v_real_m_s"] for p in points if math.isfinite(p["v_real_m_s"])]
    phs = [p["phase_time"] for p in points if math.isfinite(p["phase_time"])]
    summary = {
        "video": "video9",
        "n_impacts": len(points),
        "n_with_speed": len(vals),
        "n_points_plotted": len(direct) + len(extra),
        "sources": sources,
        "extrapolated": int(sum(p["extrapolated"] for p in points)),
        "segments": segment + 1,
        "breaks": breaks,
        "median_dt_s": med_dt,
        "gap_limit_s": gap_limit,
        "phase_range_deg": [min(phs), max(phs)] if phs else None,
        "v_range_m_s": [min(vals), max(vals)] if vals else None,
        "checks": {
            "all_points_have_phase": all(math.isfinite(p["phase_time"]) for p in points),
            "speed_or_missing": all(math.isfinite(p["v_real_m_s"]) or p["source"] == "missing"
                                    for p in points),
            "segments_positive": segment + 1 >= 1,
        },
    }
    (CAD / "video9_v_pre_vs_phase_polyline_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "video9_v_pre_vs_phase_polyline.svg",
              PIC / "video9_v_pre_vs_phase_polyline.png",
              CAD / "video9_v_pre_vs_phase_polyline.csv",
              CAD / "video9_v_pre_vs_phase_polyline_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
