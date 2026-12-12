#!/usr/bin/env python3
"""Отклонение реального хода стола от синусоиды.

Для каждого стабильного фрагмента (frequency_fragments, >=20 с) и для каждого
видео целиком:

    z(phi) = C0 + D*t + A1*sin(phi+psi) + sum_{k>=2} A_k*sin(k*phi+psi_k)

Метрики:
    RMS/A1       — RMS остатка после первой гармоники + дрейфа
    THD          — sqrt(sum_{k>=2} A_k^2) / A1
    max/A1       — максимальное отклонение
    R2           — качество первой гармоники

Читает только movie04 и frequency_fragments. Пишет только в stages/movie05/1D/.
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
FRAG = STAGE.parent / "frequency_fragments" / "cad" / "fragments.csv"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
VIDEOS = tuple(f"video{i}" for i in range(1, 14))
KMAX = 6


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


def load_frames(video: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rows = read_csv(MOVIE04 / video / "cad" / "measurements.csv")
    t, z, ph = [], [], []
    for r in rows:
        if r.get("row_type") != "frame":
            continue
        tv = num(r.get("t_video"))
        zv = num(r.get("z_table_mm"))
        pv = num(r.get("phase_deg"))
        if np.isfinite(tv) and np.isfinite(zv) and np.isfinite(pv):
            t.append(tv)
            z.append(zv)
            ph.append(pv)
    return np.array(t, float), np.array(z, float), np.array(ph, float)


def load_impacts(video: str) -> np.ndarray:
    rows = read_csv(MOVIE04 / video / "cad" / "impacts.csv")
    t = np.array([num(r.get("t_video")) for r in rows], float)
    return t[np.isfinite(t)]


def fit_harmonics(t: np.ndarray, z: np.ndarray, phase: np.ndarray,
                  kmax: int = KMAX) -> dict:
    good = np.isfinite(t) & np.isfinite(z) & np.isfinite(phase)
    t, z, phase = t[good], z[good], phase[good]
    n = len(t)
    if n < 50:
        return dict(n=n)
    tr = t - t[0]
    a = np.radians(phase)
    cols = [np.ones(n), tr]
    for k in range(1, kmax + 1):
        cols.extend([np.cos(k * a), np.sin(k * a)])
    X = np.column_stack(cols)
    coef, *_ = np.linalg.lstsq(X, z, rcond=None)
    model_all = X @ coef
    # первая гармоника + дрейф
    fundamental = coef[0] + coef[1] * tr + coef[2] * np.cos(a) + coef[3] * np.sin(a)
    resid = z - fundamental
    rms = float(np.sqrt(np.mean(resid ** 2)))
    A1 = float(math.hypot(coef[2], coef[3]))
    if A1 <= 0:
        return dict(n=n)
    amps = []
    for k in range(2, kmax + 1):
        c, s = coef[2 + 2 * (k - 1)], coef[3 + 2 * (k - 1)]
        amps.append(float(math.hypot(c, s)))
    thd = float(math.sqrt(sum(x * x for x in amps)) / A1) if amps else 0.0
    ss_res = float(np.sum((z - fundamental) ** 2))
    ss_tot = float(np.sum((z - np.mean(z)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return dict(
        n=n, A1_mm=A1, rms_mm=rms, rms_rel=rms / A1,
        thd=thd, max_rel=float(np.max(np.abs(resid)) / A1),
        r2=r2,
        h2=amps[0] / A1 if len(amps) > 0 else float("nan"),
        h3=amps[1] / A1 if len(amps) > 1 else float("nan"),
        h4=amps[2] / A1 if len(amps) > 2 else float("nan"),
        phase_span=float(np.ptp(phase)),
    )


def fit_cycle(ph: np.ndarray, z: np.ndarray, kmax: int = KMAX) -> dict:
    """Синусоида внутри одного цикла; убирает медленный дрейф амплитуды."""
    n = len(ph)
    if n < 12:
        return {}
    if np.any(np.diff(ph) < -0.5):
        return {}
    if float(np.ptp(ph)) < 300.0:
        return {}
    a = np.radians(ph)
    X = np.column_stack([np.ones(n), np.cos(a), np.sin(a)])
    coef, *_ = np.linalg.lstsq(X, z, rcond=None)
    resid = z - X @ coef
    A1 = float(math.hypot(coef[1], coef[2]))
    if A1 <= 0:
        return {}
    cols = [np.ones(n)]
    for k in range(1, kmax + 1):
        cols.extend([np.cos(k * a), np.sin(k * a)])
    Xh = np.column_stack(cols)
    ch, *_ = np.linalg.lstsq(Xh, z, rcond=None)
    amps = []
    for k in range(2, kmax + 1):
        amps.append(float(math.hypot(ch[1 + 2 * (k - 1)],
                                     ch[2 + 2 * (k - 1)])))
    thd = float(math.sqrt(sum(x * x for x in amps)) / A1) if amps else 0.0
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((z - np.mean(z)) ** 2))
    return dict(
        n=n, A1_mm=A1,
        rms_mm=float(np.sqrt(np.mean(resid ** 2))),
        rms_rel=float(np.sqrt(np.mean(resid ** 2)) / A1),
        thd=thd, max_rel=float(np.max(np.abs(resid)) / A1),
        r2=1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan"),
        h2=amps[0] / A1 if len(amps) > 0 else float("nan"),
        h3=amps[1] / A1 if len(amps) > 1 else float("nan"),
        h4=amps[2] / A1 if len(amps) > 2 else float("nan"),
        phase_span=float(np.ptp(ph)),
    )


def main() -> None:
    FIG.mkdir(exist_ok=True)
    PIC.mkdir(exist_ok=True)
    frags = read_csv(FRAG)
    by_video: dict[str, list[dict]] = {v: [] for v in VIDEOS}
    for r in frags:
        if float(num(r.get("duration_s"))) >= 20.0:
            by_video.setdefault(r["video"], []).append(r)
    # video6 отсутствует в frequency_fragments — отдельный интервал
    by_video["video6"] = []

    frames = {v: load_frames(v) for v in VIDEOS}
    impact_t = {v: load_impacts(v) for v in VIDEOS}

    rows = []
    cycle_rows = []
    per_video = {}
    for v in VIDEOS:
        t, z, ph = frames[v]
        imp = impact_t[v]
        if len(imp):
            active = (t >= np.min(imp)) & (t <= np.max(imp))
            t, z, ph = t[active], z[active], ph[active]
        g = fit_harmonics(t, z, ph)
        g.update(video=v, fragment="all", t0=float(t[0]) if len(t) else None,
                 t1=float(t[-1]) if len(t) else None,
                 duration=float(t[-1] - t[0]) if len(t) > 1 else None,
                 f_real_hz=float("nan"))
        rows.append(g)

        seg_stats = []
        for fr in by_video.get(v, []):
            t0, t1 = float(num(fr["t0_video"])), float(num(fr["t1_video"]))
            sel = (t >= t0) & (t < t1)
            s = fit_harmonics(t[sel], z[sel], ph[sel])
            if s.get("n", 0) < 50 or not np.isfinite(s.get("A1_mm", np.nan)):
                continue
            s.update(video=v, fragment=fr["fragment"], t0=t0, t1=t1,
                     duration=t1 - t0,
                     f_real_hz=float(num(fr.get("f_real_med"))))
            rows.append(s)
            seg_stats.append(s)
        if v == "video6" and v in by_video and not seg_stats:
            # весь интервал как один диагностический фрагмент
            g2 = dict(g)
            g2.update(fragment="all", t0=float(t[0]), t1=float(t[-1]),
                      duration=float(t[-1] - t[0]))
            seg_stats.append(g2)

        # по-цикловая форма: детрендим медленный дрейф и режем по переходам
        # детрендированного z; фаза внутри цикла — локальная 0…360°.
        try:
            summary_v = json.loads((MOVIE04 / v / "cad" / "summary.json")
                                   .read_text(encoding="utf-8"))
            T = float(summary_v.get("table_period_s", 1.7))
        except Exception:
            T = 1.7
        if len(t) > 10:
            fps = 1.0 / float(np.median(np.diff(t)))
            win = int(round(2.2 * T * fps))
            win += (win % 2 == 0)
            win = max(7, min(win, len(z) - (1 - len(z) % 2)))
            if win % 2 == 0:
                win -= 1
            if win >= 7 and win < len(z):
                zd = z - savgol_filter(z, win, 2, mode="interp")
                crossings = []
                for i in range(1, len(zd)):
                    if zd[i - 1] < 0 <= zd[i] and zd[i] != zd[i - 1]:
                        crossings.append(t[i - 1] - zd[i - 1]
                                         * (t[i] - t[i - 1])
                                         / (zd[i] - zd[i - 1]))
                for a, b in zip(crossings[:-1], crossings[1:]):
                    dur = b - a
                    if not (0.5 * T <= dur <= 2.0 * T):
                        continue
                    sel = (t >= a) & (t < b)
                    if sel.sum() < 12:
                        continue
                    phc = 360.0 * (t[sel] - a) / dur
                    s = fit_cycle(phc, z[sel])
                    if not s:
                        continue
                    s.update(video=v, fragment="cycle",
                             t0=float(a), t1=float(b), duration=float(dur),
                             f_real_hz=float(16.0 / dur))
                    cycle_rows.append(s)
        per_video[v] = dict(global_fit=g, fragments=seg_stats,
                            cycle_median={k: float(np.median(
                                [x[k] for x in cycle_rows
                                 if x["video"] == v]))
                                for k in ("rms_rel", "thd", "max_rel", "r2")
                                if any(x["video"] == v for x in cycle_rows)})

    # статистика по фрагментам (все видео, включая video6 отдельно)
    frags_all = [r for r in rows if r.get("fragment") != "all"]
    frags_12 = [r for r in frags_all if r["video"] != "video6"]
    def stats(rs: list[dict]) -> dict:
        vals = [r for r in rs if np.isfinite(r.get("rms_rel", np.nan))]
        if not vals:
            return {}
        def q(k):
            a = np.array([r[k] for r in vals if np.isfinite(r.get(k, np.nan))], float)
            return dict(median=float(np.median(a)),
                        q25=float(np.percentile(a, 25)),
                        q75=float(np.percentile(a, 75)),
                        min=float(np.min(a)), max=float(np.max(a)), n=len(a))
        return dict(rms_rel=q("rms_rel"), thd=q("thd"), max_rel=q("max_rel"),
                    r2=q("r2"), h2=q("h2"), h3=q("h3"), h4=q("h4"))
    summary = dict(
        method=dict(
            source="movie04 measurements.csv (frame z_table_mm, phase_deg)",
            fragments="frequency_fragments/cad/fragments.csv, duration>=20 s; video6 — whole active interval",
            model="z = C0 + D*t + A1*sin(phi+psi) + sum_{k=2..6} A_k*sin(k*phi+psi_k)",
            metrics="RMS/A1, THD=sqrt(sum A_k^2)/A1, max/A1, R2",
            kmax=KMAX,
        ),
        per_video=per_video,
        fragments_all=stats(frags_all),
        fragments_without_video6=stats(frags_12),
        cycles_all=stats(cycle_rows),
        cycles_without_video6=stats([r for r in cycle_rows if r["video"] != "video6"]),
        global_per_video=stats(rows),
        counts=dict(videos=len(VIDEOS), fragments_total=len(frags_all),
                    fragments_without_video6=len(frags_12),
                    cycles_total=len(cycle_rows),
                    cycles_without_video6=len([r for r in cycle_rows
                                               if r["video"] != "video6"])),
    )
    (STAGE / "cad" / "table_harmonics_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    fields = ["video", "fragment", "t0", "t1", "duration", "f_real_hz",
              "n", "A1_mm", "rms_mm", "rms_rel", "thd", "max_rel", "r2",
              "h2", "h3", "h4", "phase_span"]
    with open(STAGE / "cad" / "table_harmonics.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.8f}" if isinstance(r.get(k), float)
                            and np.isfinite(r[k]) else r.get(k, ""))
                        for k in fields})

    with open(STAGE / "cad" / "table_harmonics_cycles.csv", "w", newline="",
              encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in cycle_rows:
            w.writerow({k: (f"{r[k]:.8f}" if isinstance(r.get(k), float)
                            and np.isfinite(r[k]) else r.get(k, ""))
                        for k in fields})

    # график: пример z(phi) + бары по видео
    fig = plt.figure(figsize=(14, 8))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1.0], hspace=0.45, wspace=0.25)
    # пример: video13, первый большой фрагмент
    example_v = "video13"
    ex = next((r for r in per_video[example_v]["fragments"]
               if r.get("duration", 0) >= 20), per_video[example_v]["global_fit"])
    t, z, ph = frames[example_v]
    sel = (t >= ex.get("t0", 0)) & (t <= ex.get("t1", 1e18))
    order = np.argsort(ph[sel])
    ax = fig.add_subplot(gs[0, 0])
    ax.scatter(ph[sel][order], z[sel][order], s=5, color="#4c72b0", alpha=0.55,
               label="z_table(φ)")
    ax.set_xlabel("φ, °")
    ax.set_ylabel("z, мм")
    ax.set_title(f"Пример: {example_v}, фрагмент {ex.get('fragment')}; "
                 f"RMS/A1={ex.get('rms_rel', float('nan')):.3f}, "
                 f"THD={ex.get('thd', float('nan')):.3f}", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7)

    ax = fig.add_subplot(gs[1, 0])
    ax.barh([f"{r['video']}"] for r in []) if False else None
    # aggregate per video median
    labels, rmsv, thdv = [], [], []
    for v in VIDEOS:
        rr = [x for x in cycle_rows if x["video"] == v]
        if not rr:
            continue
        labels.append(v)
        rmsv.append(float(np.median([x["rms_rel"] for x in rr])))
        thdv.append(float(np.median([x["thd"] for x in rr])))
    yy = np.arange(len(labels))
    ax.barh(yy - 0.18, rmsv, height=0.34, color="#4c72b0", label="RMS/A1")
    ax.barh(yy + 0.18, thdv, height=0.34, color="#dd8452", label="THD")
    ax.set_yticks(yy)
    ax.set_yticklabels(labels, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("доля от A1")
    ax.set_title("По циклам: медианы RMS/A1 и THD", fontsize=9)
    ax.grid(True, axis="x", alpha=0.3)
    ax.legend(fontsize=7)

    # harmonics bar for example
    ax = fig.add_subplot(gs[:, 1])
    hs = [("2", ex.get("h2", np.nan)), ("3", ex.get("h3", np.nan)),
          ("4", ex.get("h4", np.nan))]
    ax.bar([x[0] for x in hs], [x[1] for x in hs], color="#55a868")
    ax.set_xlabel("номер гармоники k")
    ax.set_ylabel("A_k / A1")
    ax.set_title(f"{example_v}: относительные гармоники", fontsize=9)
    ax.grid(True, axis="y", alpha=0.3)
    fig.suptitle("Отклонение хода стола от синусоиды", fontsize=13)
    fig.savefig(FIG / "table_harmonics.svg")
    fig.savefig(PIC / "table_harmonics.png", dpi=170)
    plt.close(fig)

    print("per-video global: video n A1 rms_rel thd max_rel r2")
    for r in rows:
        if r.get("fragment") == "all":
            print(f"{r['video']} {r.get('n')} {r.get('A1_mm'):.3f} "
                  f"{r.get('rms_rel'):.4f} {r.get('thd'):.4f} "
                  f"{r.get('max_rel'):.4f} {r.get('r2'):.4f}")
    s = summary["fragments_without_video6"]
    print("fragments (without video6):", json.dumps(s, indent=1, ensure_ascii=False))
    print("cycles (all):", json.dumps(summary["cycles_all"], indent=1,
                                     ensure_ascii=False))


if __name__ == "__main__":
    main()
