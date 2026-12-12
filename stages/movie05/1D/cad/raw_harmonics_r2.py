#!/usr/bin/env python3
"""R² синус-фита по циклам на СЫРЫХ данных кромки (все 13 видео).

Источники:
  video1…video6  — stages/movie04/videoN/cad/table.csv
  video7…video13 — stages/movie04/videoN/cad/edge_line.csv
  (video7/video8: edge_line.csv уже сглажен Hampel/SavGol — помечено)

Метод (как в table_harmonics / raw_edge_audit):
  z = -y
  детренд SavGol с окном ~2.2 периода стола
  переходы z снизу вверх (подъём кромки)
  внутри каждого цикла: z = C0 + a·cosφ + b·sinφ
  R² = 1 - SSE/SST

По видео и суммарно: медиана R² по циклам, n циклов, Q25/Q75.
Сравнение с уже посчитанным filtered R² (table_harmonics_summary.json,
медиана R² по циклам на videoN/cad/measurements.csv).

Читает только movie04 и table_harmonics_summary.json; пишет в 1D.
"""
from __future__ import annotations

import csv
import json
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
FILTERED_SUMMARY = HERE / "table_harmonics_summary.json"

sys.path.insert(0, str(HERE))
import table_harmonics as th  # noqa: E402

# источник данных кромки по видео; note — состояние сглаживания
SOURCES = {
    **{f"video{i}": ("table.csv", "table.csv (movie04)") for i in range(1, 7)},
    **{f"video{i}": ("edge_line.csv", "edge_line.csv (movie04)")
       for i in range(7, 14)},
}
SG_ALREADY = {"video7", "video8"}  # edge_line.csv уже Hamming/SavGol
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


def load_series(video: str, name: str) -> tuple[np.ndarray, np.ndarray]:
    rows = read_csv(MOVIE04 / video / "cad" / name)
    t = np.array([num(r.get("t")) for r in rows], float)
    y = np.array([num(r.get("y")) for r in rows], float)
    keep = np.isfinite(t) & np.isfinite(y)
    return t[keep], -y[keep]  # z = -y


def load_impact_times(video: str) -> np.ndarray:
    rows = read_csv(MOVIE04 / video / "cad" / "impacts.csv")
    t = np.array([num(r.get("t_video")) for r in rows], float)
    return t[np.isfinite(t)]


def period_of(video: str) -> float:
    try:
        s = json.loads((MOVIE04 / video / "cad" / "summary.json")
                       .read_text(encoding="utf-8"))
        return float(s.get("table_period_s", 1.7))
    except Exception:
        return 1.7


def cycles(t: np.ndarray, z: np.ndarray, period: float) -> list[dict]:
    """То же, что raw_edge_audit.cycles: SavGol-детренд -> циклы -> fit_cycle."""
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


def stats(vals: list[float]) -> dict:
    a = np.array([v for v in vals if np.isfinite(v)], float)
    if not a.size:
        return dict(n=0)
    return dict(n=int(a.size), median=float(np.median(a)),
                q25=float(np.percentile(a, 25)),
                q75=float(np.percentile(a, 75)),
                min=float(np.min(a)), max=float(np.max(a)))


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)

    filtered = json.loads(FILTERED_SUMMARY.read_text(encoding="utf-8"))
    filt_global = filtered["cycles_all"]["r2"]
    filt_per_video = {v: filtered["per_video"][v].get("cycle_median", {}).get("r2")
                      for v in VIDEOS}

    rows = []
    per_video = {}
    raw_all: list[float] = []
    for v in VIDEOS:
        name, label = SOURCES[v]
        period = period_of(v)
        imp = load_impact_times(v)
        t, z = load_series(v, name)
        if len(imp):
            sel = (t >= np.min(imp)) & (t <= np.max(imp))
            t, z = t[sel], z[sel]
        cy = cycles(t, z, period)
        vals = [c["r2"] for c in cy if np.isfinite(c.get("r2", np.nan))]
        for c in cy:
            rows.append(dict(
                video=v, source=name, smoothing=("SG (already)" if v in SG_ALREADY
                                                 else "raw"),
                t0=c["t0"], t1=c["t1"], duration=c["duration"],
                n=c["n"], A1=c.get("A1_mm", float("nan")),
                r2=c.get("r2", float("nan")),
                rms_rel=c.get("rms_rel", float("nan")),
                thd=c.get("thd", float("nan")),
            ))
        raw_all.extend(vals)
        per_video[v] = dict(source=name, source_label=label,
                            already_sg=(v in SG_ALREADY),
                            raw=stats(vals),
                            filtered_r2=filt_per_video[v])

    raw_glob = stats(raw_all)
    raw_video_medians = [per_video[v]["raw"].get("median") for v in VIDEOS
                         if per_video[v]["raw"].get("n")]
    filt_video_medians = [per_video[v]["filtered_r2"] for v in VIDEOS
                          if per_video[v]["filtered_r2"] is not None]
    video_extremes = dict(
        raw=dict(min=min(raw_video_medians), max=max(raw_video_medians),
                 min_video=min((v for v in VIDEOS
                                if per_video[v]["raw"].get("median") == min(raw_video_medians)),
                               key=lambda v: v),
                 max_video=max((v for v in VIDEOS
                                if per_video[v]["raw"].get("median") == max(raw_video_medians)),
                               key=lambda v: v)),
        filtered=dict(min=min(filt_video_medians), max=max(filt_video_medians),
                      min_video=min((v for v in VIDEOS
                                     if per_video[v]["filtered_r2"] == min(filt_video_medians)),
                                    key=lambda v: v),
                      max_video=max((v for v in VIDEOS
                                     if per_video[v]["filtered_r2"] == max(filt_video_medians)),
                                    key=lambda v: v)),
    )

    fields = ["video", "source", "smoothing", "t0", "t1", "duration", "n",
              "A1", "r2", "rms_rel", "thd"]
    with open(HERE / "raw_harmonics_r2.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.8f}" if isinstance(r[k], float)
                            and np.isfinite(r[k]) else r[k])
                        for k in fields})

    summary = dict(
        method=dict(
            sources={
                "video1…video6": "movie04/videoN/cad/table.csv",
                "video7…video13": "movie04/videoN/cad/edge_line.csv",
            },
            already_sg=sorted(SG_ALREADY),
            signal="z = -y",
            detrend="SavGol, window ≈ 2.2 * table_period",
            cycles="upward crossings of detrended z; 0.5T ≤ duration ≤ 2T",
            fit="z = C0 + a*cos(phi) + b*sin(phi) per cycle",
            r2="1 - SSE/SST",
            compare="filtered R2 = table_harmonics_summary.json cycle median",
        ),
        per_video=per_video,
        raw_cycles_all=raw_glob,
        filtered_cycles_all=filt_global,
        video_median_extremes=video_extremes,
        counts=dict(videos=len(VIDEOS), cycles_raw=raw_glob["n"]),
    )
    (HERE / "raw_harmonics_r2_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    # --- график: raw vs filtered медиана R² по видео --------------------
    vids = list(VIDEOS)
    x = np.arange(len(vids))
    raw_med = [per_video[v]["raw"].get("median", np.nan) for v in vids]
    raw_q25 = [per_video[v]["raw"].get("q25", np.nan) for v in vids]
    raw_q75 = [per_video[v]["raw"].get("q75", np.nan) for v in vids]
    fil_med = [per_video[v]["filtered_r2"] for v in vids]

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 6.4),
                             gridspec_kw=dict(width_ratios=[1.7, 1.0]))
    ax = axes[0]
    yerr = np.array([[m - q25 if np.isfinite(m) and np.isfinite(q25) else 0
                      for m, q25 in zip(raw_med, raw_q25)],
                     [q75 - m if np.isfinite(m) and np.isfinite(q75) else 0
                      for m, q75 in zip(raw_med, raw_q75)]])
    ax.bar(x - 0.19, raw_med, width=0.36, color="#d1495b",
           yerr=yerr, capsize=3, label="raw edge (медиана, Q25…Q75)")
    ax.bar(x + 0.19, fil_med, width=0.36, color="#2b6ca3",
           label="filtered (table_harmonics, медиана)")
    ax.axhline(raw_glob["median"], color="#d1495b", linestyle=":",
               linewidth=1.1, label=f"raw общая медиана {raw_glob['median']:.3f}")
    ax.axhline(filt_global["median"], color="#2b6ca3", linestyle="--",
               linewidth=1.1,
               label=f"filtered общая медиана {filt_global['median']:.3f}")
    ax.set_xticks(x)
    ax.set_xticklabels(vids, rotation=40, ha="right", fontsize=8)
    ax.set_ylabel("медиана R² по циклам")
    ax.set_ylim(0.0, 1.02)
    ax.set_title("R² синус-фита по циклам: сырая кромка vs filtered", fontsize=10)
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend(fontsize=7.2, loc="lower left")
    for i, v in enumerate(vids):
        if v in SG_ALREADY:
            ax.text(i - 0.19, ax.get_ylim()[1] * 0.98, "SG",
                    ha="center", va="top", fontsize=6.5, color="#7a1020",
                    rotation=90)

    # правая панель: распределение R² по циклам (raw)
    ax = axes[1]
    data = [np.array([r["r2"] for r in rows
                      if r["video"] == v and np.isfinite(r["r2"])])
            for v in vids]
    ax.boxplot(data, orientation="vertical", widths=0.6, showfliers=False,
               medianprops=dict(color="#d1495b", linewidth=1.2))
    ax.set_xticks(np.arange(1, len(vids) + 1))
    ax.set_xticklabels([v.replace("video", "") for v in vids], fontsize=8)
    ax.set_xlabel("видео")
    ax.set_ylabel("R² цикл (raw)")
    ax.set_ylim(0.0, 1.02)
    ax.set_title("Распределение R² по циклам (raw)", fontsize=10)
    ax.grid(True, axis="y", alpha=0.3)

    fig.suptitle("R² на СЫРЫХ данных кромки (video1…13)", fontsize=12)
    fig.text(0.012, 0.012,
             "video1…6: table.csv; video7…13: edge_line.csv "
             "(video7/8 edge_line уже SG — отмечено). "
             "filtered: movie04 measurements.csv (table_harmonics).",
             fontsize=7.2, color="#444444")
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(FIG / "raw_harmonics_r2.svg")
    fig.savefig(PIC / "raw_harmonics_r2.png", dpi=170)
    plt.close(fig)

    print("video cycles raw_med raw_q25 raw_q75 filt_med source")
    for v in vids:
        r = per_video[v]["raw"]
        print(f"{v:8s} {r['n']:4d} {r['median']:.4f} {r['q25']:.4f} "
              f"{r['q75']:.4f} {per_video[v]['filtered_r2']:.4f} "
              f"{per_video[v]['source']}")
    print(f"raw all: n={raw_glob['n']} median={raw_glob['median']:.4f} "
          f"q25={raw_glob['q25']:.4f} q75={raw_glob['q75']:.4f} "
          f"min={raw_glob['min']:.4f} max={raw_glob['max']:.4f}")
    print(f"filtered all: n={filt_global['n']} median={filt_global['median']:.4f}")


if __name__ == "__main__":
    main()
