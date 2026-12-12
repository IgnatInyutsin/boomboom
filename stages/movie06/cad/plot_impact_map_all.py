#!/usr/bin/env python3
"""Impact map для всех video1…video13: v_ball_pre от фазы удара.

x = phase_time_deg (время-фаза удара, 0…360)
y = v_ball_pre (реальное время, м/с; v<0 — вниз)

Скорость: directly из impacts.csv, иначе e_recalc_all, иначе
экстраполяция по measurements.csv.

Выход:
  fig/impact_map_v_before_phi_all_videos.svg
  pic/impact_map_v_before_phi_all_videos.png
  cad/impact_map_v_before_phi.csv
  cad/impact_map_v_before_phi_summary.json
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
from scipy.signal import savgol_filter

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
STAGES = STAGE.parent
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
DPI = 200
K = 16.0
VIDEOS = tuple(range(1, 14))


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


def load_phase_map() -> dict[tuple[str, str], dict]:
    out = {}
    for r in read_csv(CAD / "all_points.csv"):
        if r.get("source") != "movie04":
            continue
        key = (r["video"], str(r["impact_id"]).strip())
        out[key] = {
            "phase_time": num(r.get("phase_time_deg")),
            "phase_height": num(r.get("phase_deg")),
            "one_t": int(num(r.get("one_t_main")) == 1),
            "used": int(num(r.get("used_main")) == 1),
            "f": num(r.get("f_real_hz")),
            "t": num(r.get("t_video")),
        }
    return out


def load_erecalc() -> dict[tuple[str, str], float]:
    out = {}
    for r in read_csv(STAGES / "movie05" / "e_recalc_all" / "all_impacts.csv"):
        key = (r.get("video", ""), str(r.get("id", "")).strip())
        v = num(r.get("v_ball_pre_video"))
        if math.isfinite(v):
            out.setdefault(key, []).append(v)
    return {k: float(np.median(vs)) for k, vs in out.items()}


def load_frames(video: int) -> tuple[np.ndarray, np.ndarray]:
    path = STAGES / "movie04" / f"video{video}" / "cad" / "measurements.csv"
    rows = [r for r in read_csv(path) if r.get("row_type") == "frame"]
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


def extrapolate_pre(t: float, tf: np.ndarray, zf: np.ndarray) -> tuple[float, str]:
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
    phase_map = load_phase_map()
    erecalc = load_erecalc()
    # Сортировка видео по средней реальной частоте (возрастание).
    freq_pre = defaultdict(list)
    for (vname, _), ph in phase_map.items():
        if ph.get("used") and math.isfinite(ph.get("f", float("nan"))):
            freq_pre[vname].append(ph["f"])
    videos = sorted(
        VIDEOS,
        key=lambda v: (float(np.mean(freq_pre[f"video{v}"]))
                       if freq_pre[f"video{v}"] else float("inf")),
    )
    rows_all = []
    by_video = {}
    freq_vals = defaultdict(list)
    for video in videos:
        vname = f"video{video}"
        imp = read_csv(STAGES / "movie04" / vname / "cad" / "impacts.csv")
        tf, zf = load_frames(video)
        rows = []
        sources = defaultdict(int)
        for r in imp:
            iid = str(r.get("id", "")).strip()
            t = num(r.get("t_video"))
            ph = phase_map.get((vname, iid), {})
            phase = ph.get("phase_time", float("nan"))
            phase_h = ph.get("phase_height", float("nan"))
            one_t = ph.get("one_t", 0)
            used = ph.get("used", 0)
            f = ph.get("f", float("nan"))
            v_video = num(r.get("v_ball_pre"))
            source = "direct"
            if not math.isfinite(v_video):
                v_video = erecalc.get((vname, iid), float("nan"))
                source = "e_recalc" if math.isfinite(v_video) else "missing"
            if not math.isfinite(v_video):
                v_video, source = extrapolate_pre(t, tf, zf)
            sources[source] += 1
            if math.isfinite(f) and used:
                freq_vals[video].append(f)
            v_real = v_video * K / 1000.0 if math.isfinite(v_video) else float("nan")
            phase_centered = (((phase - 90.0 + 180.0) % 360.0) - 180.0
                              if math.isfinite(phase) else float("nan"))
            row = {
                "video": vname, "impact_id": iid, "t_video": t,
                "phase_time_deg": phase, "phase_centered_deg": phase_centered,
                "phase_height_deg": phase_h,
                "v_before_video_mm_s": v_video,
                "v_before_real_m_s": v_real,
                "v_source": source,
                "extrapolated": int(source in ("parabola", "linear")),
                "used_main": used, "one_t_main": one_t,
                "f_real_hz": f,
            }
            rows.append(row)
            rows_all.append(row)
        by_video[vname] = {
            "n_impacts": len(rows),
            "n_with_phase": sum(math.isfinite(r["phase_time_deg"]) for r in rows),
            "n_with_speed": sum(math.isfinite(r["v_before_real_m_s"]) for r in rows),
            "sources": dict(sources),
        }
        print(f"{vname}: {len(rows)} impacts, sources={dict(sources)}")

    # CSV
    fields = ["video", "impact_id", "t_video", "phase_time_deg",
              "phase_centered_deg", "phase_height_deg", "v_before_video_mm_s",
              "v_before_real_m_s", "v_source", "extrapolated", "used_main",
              "one_t_main", "f_real_hz"]
    with open(CAD / "impact_map_v_before_phi.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows_all:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v)
                        for k, v in r.items()})

    # grid
    valid = [r for r in rows_all
             if math.isfinite(r["phase_time_deg"])
             and math.isfinite(r["v_before_real_m_s"])]
    yall = np.array([r["v_before_real_m_s"] for r in valid], float)
    ylo, yhi = float(np.min(yall)), float(np.max(yall))
    pad = 0.05 * (yhi - ylo + 1e-9)
    fig, axes = plt.subplots(4, 4, figsize=(22.0, 18.0), dpi=DPI,
                             sharex=True, sharey=True)
    axes = axes.ravel()
    for ax, video in zip(axes, videos):
        vname = f"video{video}"
        rows = [r for r in valid if r["video"] == vname]
        x = np.array([r["phase_time_deg"] for r in rows], float)
        y = np.array([r["v_before_real_m_s"] for r in rows], float)
        one = np.array([r["one_t_main"] for r in rows], int)
        extra = np.array([r["extrapolated"] for r in rows], int)
        ax.scatter(x[one == 0], y[one == 0], s=12, color="#1f4e79",
                   alpha=0.55, edgecolor="none", zorder=3)
        ax.scatter(x[one == 1], y[one == 1], s=22, color="#e66101",
                   alpha=0.9, edgecolor="white", linewidth=0.25, zorder=4)
        if np.any(extra == 1):
            ax.scatter(x[extra == 1], y[extra == 1], s=22, marker="x",
                       color="#d62728", linewidth=0.9, zorder=5)
        ax.axhline(0.0, color="#aaaaaa", linewidth=0.5)
        f = np.array([r["f_real_hz"] for r in rows
                      if math.isfinite(r["f_real_hz"])], float)
        fmean = float(np.mean(f)) if len(f) else float("nan")
        title = f"video{video}, f_ср≈{fmean:.2f} Гц, N={len(rows)}"
        if video == 6:
            title += " (диаг.)"
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlim(0, 360)
        ax.set_ylim(ylo - pad, yhi + pad)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.grid(True, color="#e0e0e0", linewidth=0.5)
        ax.set_axisbelow(True)
    for ax in axes[len(videos):]:
        ax.set_visible(False)
    for ax in axes[-4:]:
        ax.set_xlabel("φ, ° (время-фаза, 0…360)", fontsize=9)
    for ax in axes[::4]:
        ax.set_ylabel("v_ball_pre, м/с", fontsize=9)
    fig.suptitle("Impact map: v_ball_pre от время-фазы удара, все video1…video13; "
                 "панели отсортированы по средней f; φ = 0…360; "
                 "оранжевые — 1T, красные × — экстраполяция",
                 fontsize=13.5, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(FIG / "impact_map_v_before_phi_all_videos.svg")
    fig.savefig(PIC / "impact_map_v_before_phi_all_videos.png")
    plt.close(fig)

    sources = defaultdict(int)
    for r in rows_all:
        sources[r["v_source"]] += 1
    summary = {
        "source": "movie04/videoN/cad/impacts.csv + all_points.csv + e_recalc_all + measurements.csv",
        "x": "phase_time_deg (0…360)",
        "y": "v_before_real_m_s",
        "n_impacts": len(rows_all),
        "n_plotted": len(valid),
        "n_phase_missing": sum(not math.isfinite(r["phase_time_deg"]) for r in rows_all),
        "n_speed_missing": sum(not math.isfinite(r["v_before_real_m_s"]) for r in rows_all),
        "sources": dict(sources),
        "n_extrapolated": sum(r["extrapolated"] for r in rows_all),
        "v_range_m_s": [float(np.min(yall)), float(np.max(yall))] if len(yall) else None,
        "by_video": by_video,
        "checks": {
            "events_le_1163": len(rows_all) == 1163,
            "plotted_positive": len(valid) > 0,
            "phase_range": bool(np.all(
                (np.array([r["phase_time_deg"] for r in valid]) >= 0)
                & (np.array([r["phase_time_deg"] for r in valid]) < 360))),
        },
    }
    (CAD / "impact_map_v_before_phi_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    for p in [FIG / "impact_map_v_before_phi_all_videos.svg",
              PIC / "impact_map_v_before_phi_all_videos.png",
              CAD / "impact_map_v_before_phi.csv",
              CAD / "impact_map_v_before_phi_summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")
    print(json.dumps({k: summary[k] for k in
                      ("n_impacts", "n_plotted", "n_phase_missing",
                       "n_speed_missing", "sources", "n_extrapolated",
                       "v_range_m_s")}, indent=1, ensure_ascii=False))
    print("checks:", json.dumps(summary["checks"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
