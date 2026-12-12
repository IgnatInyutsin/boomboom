#!/usr/bin/env python3
"""Проверка согласования фазы φ и скорости стола v_table.

Для гармонического стола:
    v_table = A·cos(φ − φ0) + E

φ0 ≈ 0   — фаза согласована;
φ0 ≈ 180 — фаза перевёрнута;
φ0 ≈ ±90 — сдвиг на четверть периода.

Читает только stages/movie04/video*/cad/{measurements,impacts}.csv.
Пишет только в stages/movie05/1D/.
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
MOVIE04 = STAGE.parents[1] / "movie04"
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


def wrap180(x: float) -> float:
    return (x + 180.0) % 360.0 - 180.0


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def load_measurements(video: str) -> tuple[list[dict], list[dict]]:
    rows = read_csv(MOVIE04 / video / "cad" / "measurements.csv")
    frames = [r for r in rows if r.get("row_type") == "frame"]
    impacts = [r for r in rows if r.get("row_type") == "impact"]
    return frames, impacts


def fit_phase(v: np.ndarray, phase: np.ndarray) -> dict:
    good = np.isfinite(v) & np.isfinite(phase)
    v = v[good]
    phase = phase[good]
    if len(v) < 8:
        return dict(n=int(len(v)), corr_cos=float("nan"),
                    corr_sin=float("nan"), C=float("nan"), D=float("nan"),
                    E=float("nan"), A=float("nan"), phi0_deg=float("nan"),
                    r_fit=float("nan"))
    a = np.radians(phase)
    c, s = np.cos(a), np.sin(a)
    design = np.column_stack([c, s, np.ones_like(c)])
    coef, *_ = np.linalg.lstsq(design, v, rcond=None)
    C, D, E = (float(x) for x in coef)
    model = design @ coef
    A = float(math.hypot(C, D))
    phi0 = float(math.degrees(math.atan2(D, C)))
    phi0 = wrap180(phi0)
    if np.std(v) > 1e-12 and np.std(model) > 1e-12:
        r_fit = float(np.corrcoef(v, model)[0, 1])
    else:
        r_fit = float("nan")
    return dict(
        n=int(len(v)),
        corr_cos=float(np.corrcoef(c, v)[0, 1]) if np.std(c) > 0 else float("nan"),
        corr_sin=float(np.corrcoef(s, v)[0, 1]) if np.std(s) > 0 else float("nan"),
        C=C, D=D, E=E, A=A, phi0_deg=phi0, r_fit=r_fit,
    )


def classify_phi0(phi0: float) -> str:
    if not np.isfinite(phi0):
        return "no data"
    if abs(phi0) <= 15.0:
        return "aligned"
    if abs(abs(phi0) - 180.0) <= 15.0:
        return "inverted"
    if abs(abs(phi0) - 90.0) <= 15.0:
        return "quarter shift"
    return "other shift"


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    rows_out = []
    per_video = {}
    plot_data = {}
    pooled_v, pooled_phase = [], []

    for v in VIDEOS:
        frames, impacts = load_measurements(v)
        imp_t = np.array([num(r.get("t_video")) for r in impacts], float)
        imp_t = imp_t[np.isfinite(imp_t)]
        t0 = float(np.min(imp_t)) if len(imp_t) else -np.inf
        t1 = float(np.max(imp_t)) if len(imp_t) else np.inf

        ft = np.array([num(r.get("t_video")) for r in frames], float)
        fv = np.array([num(r.get("v_table_mm_s")) for r in frames], float)
        fp = np.array([num(r.get("phase_deg")) for r in frames], float)
        sel = (ft >= t0) & (ft <= t1)
        ft, fv, fp = ft[sel], fv[sel], fp[sel]

        iv = np.array([num(r.get("v_table_mm_s")) for r in impacts], float)
        ip = np.array([num(r.get("phase_deg")) for r in impacts], float)

        fstat = fit_phase(fv, fp)
        istat = fit_phase(iv, ip)
        fstat["video"] = v
        fstat["subset"] = "frames"
        istat["video"] = v
        istat["subset"] = "impacts"
        fstat["class"] = classify_phi0(fstat["phi0_deg"])
        istat["class"] = classify_phi0(istat["phi0_deg"])
        rows_out.extend([fstat, istat])

        per_video[v] = dict(frames=fstat, impacts=istat)
        good = np.isfinite(fv) & np.isfinite(fp)
        pooled_v.extend(fv[good].tolist())
        pooled_phase.extend(fp[good].tolist())
        plot_data[v] = (fp[good], fv[good], fstat)

    pooled_stat = fit_phase(np.array(pooled_v, float),
                            np.array(pooled_phase, float))
    pooled_stat["video"] = "all"
    pooled_stat["subset"] = "frames pooled"
    pooled_stat["class"] = classify_phi0(pooled_stat["phi0_deg"])
    rows_out.append(pooled_stat)

    # CSV
    fields = ["video", "subset", "n", "corr_cos", "corr_sin",
              "C", "D", "E", "A", "phi0_deg", "r_fit", "class"]
    with open(HERE.parent / "cad" / "phase_velocity_check.csv", "w",
              newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows_out:
            w.writerow({k: (f"{r[k]:.6f}" if isinstance(r.get(k), float)
                            and np.isfinite(r[k]) else r.get(k, ""))
                        for k in fields})

    # summary
    summary = dict(
        formula="v_table = C*cos(phi) + D*sin(phi) + E = A*cos(phi-phi0)+E",
        phi0_deg="atan2(D,C)",
        interpretation={
            "aligned": "|phi0| <= 15 deg",
            "inverted": "|abs(phi0)-180| <= 15 deg",
            "quarter shift": "|abs(phi0)-90| <= 15 deg",
        },
        per_video=per_video,
        pooled_frames=pooled_stat,
        note=("frames restricted to first..last impact time; "
              "phase and v_table from movie04 measurements.csv"),
    )
    (HERE.parent / "cad" / "phase_velocity_check_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    # figure: v_table vs phase, 13 panels
    ncol, nrow = 4, 4
    fig, axes = plt.subplots(nrow, ncol, figsize=(20, 15), sharex=True)
    axes = axes.ravel()
    for ax, v in zip(axes, VIDEOS):
        phase, vel, stat = plot_data[v]
        if len(phase):
            ax.scatter(phase, vel, s=1.0, color="#4c72b0", alpha=0.12,
                       rasterized=True)
            # fitted curve
            if np.isfinite(stat["A"]):
                pp = np.linspace(0, 360, 721)
                vv = (stat["E"] + stat["A"]
                      * np.cos(np.radians(pp - stat["phi0_deg"])))
                ax.plot(pp, vv, color="#d62728", lw=1.5)
            lo, hi = np.nanpercentile(vel, [1, 99])
            pad = 0.08 * max(hi - lo, 1e-9)
            ax.set_ylim(lo - pad, hi + pad)
        ax.axhline(0, color="#888888", lw=0.7)
        ax.set_title(f"{v}: n={stat['n']}, φ₀={stat['phi0_deg']:.1f}°, "
                     f"r={stat['r_fit']:.3f}\n{stat['class']}", fontsize=8.5,
                     loc="left")
        ax.grid(True, color="#d5d5d5", lw=0.5, alpha=0.7)
        ax.set_axisbelow(True)
        ax.set_xlim(0, 360)
        ax.set_xticks([0, 90, 180, 270, 360])
        ax.tick_params(labelsize=7)
    for ax in axes[len(VIDEOS):]:
        ax.axis("off")
    fig.suptitle("Проверка фазы: v_table от φ; красная линия — A·cos(φ−φ₀)+E",
                 fontsize=13)
    fig.text(0.5, 0.01, "φ, градусы", ha="center", fontsize=10)
    fig.text(0.01, 0.5, "v_table, мм/с (видео)", va="center",
             rotation="vertical", fontsize=10)
    fig.tight_layout(rect=(0.02, 0.02, 1, 0.96))
    fig.savefig(FIG / "phase_velocity_check.svg")
    fig.savefig(PIC / "phase_velocity_check.png", dpi=170)
    plt.close(fig)

    print("video  subset   n     corr_cos corr_sin  phi0    r_fit  class")
    for r in rows_out:
        print(f"{r['video']:5s} {r['subset']:9s} {r['n']:5d} "
              f"{r['corr_cos']:9.4f} {r['corr_sin']:8.4f} "
              f"{r['phi0_deg']:8.2f} {r['r_fit']:7.4f}  {r['class']}")


if __name__ == "__main__":
    main()
