#!/usr/bin/env python3
"""cos(φ) от номера удара: по одному графику на каждое видео movie04.

Источник — только чтение stages/movie04:
  video*/cad/table.csv   — сырая кромка стола (t, y)
  video*/cad/impacts.csv — id и t_video всех ударов

Фаза НЕ берётся из impact-строк measurements.csv: там найден баг
интерполяции через 360→0 (34 удара около 0° испорчены).  Фаза
пересчитывается по table.csv так же, как в
frequency_fragments/cad/build_fragments.py:

  1) y сглаживается Hampel(k=2);
  2) z = -(y - mean(y));
  3) находятся переходы z снизу вверх C[k];
  4) для удара t:
       phase = 360° * (t - C[k]) / (C[k+1] - C[k]),
       если C[k] <= t < C[k+1].

Если удар не охвачен переходами, он пропускается с причиной.
cos φ = cos(radians(phase)).  φ и 360−φ дают один и тот же cos.

Выход — только внутри stages/movie05:
  cad/cos_phase_vs_impact.csv
  cad/cos_phase_vs_impact_summary.json
  fig/cos_phase_vs_impact_videoN.svg
  pic/cos_phase_vs_impact_videoN.png

Общие combined-графики (all/overlay) не строятся: пользователь хочет
один график на одно видео.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

STAGE = Path(__file__).resolve().parents[1]
MOVIE04 = STAGE.parent / "movie04"
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"

VIDEOS = tuple(f"video{i}" for i in range(1, 14))
DIAGNOSTIC = {"video6"}
NEAR_WRAP_DEG = 10.0  # «около 0/360»: phase < 10° или phase >= 350°
Y_LIM = 1.05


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


def hampel(y: np.ndarray, k: int = 2) -> np.ndarray:
    """Медианный фильтр, как в movie04/common.py (устойчив к NaN)."""
    out = np.array(y, dtype=float)
    n = len(out)
    for i in range(n):
        a = max(0, i - k)
        b = min(n, i + k + 1)
        w = out[a:b]
        w = w[np.isfinite(w)]
        if len(w):
            out[i] = np.median(w)
    return out


def read_table(video: str) -> tuple[np.ndarray, np.ndarray]:
    rows = read_csv(MOVIE04 / video / "cad" / "table.csv")
    t = np.array([num(r.get("t")) for r in rows], float)
    y = np.array([num(r.get("y")) for r in rows], float)
    keep = np.isfinite(t) & np.isfinite(y)
    return t[keep], y[keep]


def upward_crossings(t: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Переходы z = -(y - mean(y)) снизу вверх через ноль."""
    z = -(y - float(np.mean(y)))
    out = []
    for i in range(len(z) - 1):
        a, b = z[i], z[i + 1]
        if a < 0.0 <= b and b != a:
            frac = -a / (b - a)
            out.append(float(t[i] + frac * (t[i + 1] - t[i])))
    return np.array(out, float)


def phase_for_time(crossings: np.ndarray, t: float) -> tuple[float, str]:
    """Фаза по охватывающей паре переходов; (nan, reason) если нет пары."""
    if len(crossings) < 2:
        return float("nan"), "fewer than 2 crossings"
    k = int(np.searchsorted(crossings, t, side="right")) - 1
    if k < 0:
        return float("nan"), "before first upward crossing"
    if k >= len(crossings) - 1:
        return float("nan"), "after last upward crossing"
    t0, t1 = crossings[k], crossings[k + 1]
    span = t1 - t0
    if not np.isfinite(span) or span <= 0.0:
        return float("nan"), "non-positive crossing span"
    phase = 360.0 * (t - t0) / span
    return float(phase), ""


def build_points() -> tuple[list[dict], dict[str, dict]]:
    rows: list[dict] = []
    per_video: dict[str, dict] = {}
    for video in VIDEOS:
        t, y = read_table(video)
        crossings = upward_crossings(t, hampel(y, 2))
        impacts = read_csv(MOVIE04 / video / "cad" / "impacts.csv")
        ok = 0
        skipped = 0
        reasons: dict[str, int] = {}
        for row in impacts:
            impact_id = str(row.get("id", "")).strip()
            tv = num(row.get("t_video"))
            if not impact_id:
                phase, reason = float("nan"), "empty impact id"
            elif not np.isfinite(tv):
                phase, reason = float("nan"), "bad impact t_video"
            else:
                phase, reason = phase_for_time(crossings, tv)
            if np.isfinite(phase):
                used = 1
                cos_phase = math.cos(math.radians(phase))
                ok += 1
            else:
                used = 0
                cos_phase = float("nan")
                skipped += 1
                reasons[reason] = reasons.get(reason, 0) + 1
            rows.append(dict(
                video=video,
                impact_id=impact_id,
                t_video=f"{tv:.5f}" if np.isfinite(tv) else "",
                phase_deg=f"{phase:.6f}" if np.isfinite(phase) else "",
                cos_phase=f"{cos_phase:.6f}" if np.isfinite(cos_phase) else "",
                used=used,
                reason=reason,
            ))
        periods = np.diff(crossings)
        periods = periods[np.isfinite(periods) & (periods > 0.0)]
        freq_hz = float(16.0 / np.median(periods)) if periods.size else float("nan")
        per_video[video] = dict(
            impacts_total=len(impacts),
            phase_ok=ok,
            skipped=skipped,
            skip_reasons=reasons,
            n_crossings=int(len(crossings)),
            freq_hz_median=freq_hz,
        )
    return rows, per_video


def video_used(rows: list[dict], video: str) -> list[dict]:
    return [r for r in rows if r["video"] == video and r["used"] == 1]


def impact_xy(points: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    x = np.array([float(r["impact_id"]) for r in points], float)
    y = np.array([float(r["cos_phase"]) for r in points], float)
    return x, y


def nice_xticks(x: np.ndarray) -> np.ndarray:
    if len(x) == 0:
        return np.array([])
    lo, hi = float(np.min(x)), float(np.max(x))
    locator = MaxNLocator(nbins=14, integer=True)
    ticks = locator.tick_values(lo, hi)
    return ticks[(ticks >= lo) & (ticks <= hi)]


def style_axis(ax) -> None:
    ax.set_ylim(-Y_LIM, Y_LIM)
    ax.axhline(0.0, color="#666666", linewidth=0.9, zorder=1)
    ax.axhline(1.0, color="#999999", linewidth=0.8, linestyle=(0, (5, 3)), zorder=1)
    ax.axhline(-1.0, color="#999999", linewidth=0.8, linestyle=(0, (5, 3)), zorder=1)
    ax.grid(True, color="#d0d0d0", linewidth=0.5, alpha=0.7)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def diag_suffix(video: str) -> str:
    return " — диагностическое" if video in DIAGNOSTIC else ""


def plot_one(rows: list[dict], per_video: dict[str, dict], video: str) -> None:
    points = sorted(video_used(rows, video), key=lambda r: float(r["impact_id"]))
    x, y = impact_xy(points)
    stats = per_video[video]
    color = "#d95f02" if video in DIAGNOSTIC else "#1f77b4"

    fig, ax = plt.subplots(figsize=(10.4, 4.6))
    style_axis(ax)
    ax.scatter(x, y, s=26, color=color, edgecolor="white",
               linewidth=0.4, alpha=0.92, zorder=3)
    ax.set_xlabel("номер удара (id из impacts.csv)")
    ax.set_ylabel("cos φ")
    ax.set_title(
        f"{video}: cos φ от номера удара{diag_suffix(video)}; "
        f"f_real = {stats['freq_hz_median']:.2f} Гц; точек {len(points)}",
        fontsize=11.5, loc="left",
    )
    ax.set_xlim((float(np.min(x)) - 2.0, float(np.max(x)) + 2.0) if x.size else (0, 1))
    ax.set_xticks(nice_xticks(x))
    ax.text(
        0.99, 0.97,
        f"использовано {len(points)} из {stats['impacts_total']}; "
        f"пропущено {stats['skipped']}",
        transform=ax.transAxes, ha="right", va="top", fontsize=8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white",
                  edgecolor="#cccccc", alpha=0.9),
    )
    fig.text(
        0.012, 0.012,
        "φ пересчитана по table.csv (Hampel k=2, переходы z снизу вверх); "
        "cos φ = cos(radians(φ)); φ и 360−φ дают один cos.",
        fontsize=7.2, color="#444444",
    )
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(FIG / f"cos_phase_vs_impact_{video}.svg")
    fig.savefig(PIC / f"cos_phase_vs_impact_{video}.png", dpi=170)
    plt.close(fig)


def write_rows_csv(path: Path, rows: list[dict]) -> None:
    fields = ["video", "impact_id", "t_video", "phase_deg",
              "cos_phase", "used", "reason"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)
    CAD.mkdir(parents=True, exist_ok=True)

    rows, per_video = build_points()
    used = [r for r in rows if r["used"] == 1]
    skipped = [r for r in rows if r["used"] == 0]

    phases = np.array([float(r["phase_deg"]) for r in used], float)
    cosines = np.array([float(r["cos_phase"]) for r in used], float)
    n_negative = int(np.sum(cosines < 0.0))
    n_near_wrap = int(np.sum((phases < NEAR_WRAP_DEG)
                             | (phases >= 360.0 - NEAR_WRAP_DEG)))

    if used:
        assert float(np.min(phases)) >= 0.0 - 1e-9, "phase < 0"
        assert float(np.max(phases)) < 360.0 + 1e-9, "phase >= 360"
        assert float(np.min(cosines)) >= -1.0 - 1e-9, "cos < -1"
        assert float(np.max(cosines)) <= 1.0 + 1e-9, "cos > 1"
        assert np.all(np.isfinite(phases)), "non-finite phase in used rows"
        assert np.all(np.isfinite(cosines)), "non-finite cos in used rows"

    write_rows_csv(CAD / "cos_phase_vs_impact.csv", rows)

    summary = {
        "source": "stages/movie04/video*/cad/{table,impacts}.csv",
        "method": {
            "smoothing": "Hampel(k=2)",
            "signal": "z = -(y - mean(y))",
            "crossings": "z: снизу вверх через 0",
            "phase": "360 * (t - C[k]) / (C[k+1] - C[k]), C[k] <= t < C[k+1]",
            "cos_phase": "cos(radians(phase_deg))",
            "phase_source": "пересчёт по table.csv, не measurements.csv",
            "near_wrap_deg": NEAR_WRAP_DEG,
            "videos": list(VIDEOS),
            "diagnostic_videos": sorted(DIAGNOSTIC),
        },
        "totals": {
            "impacts_total": len(rows),
            "phase_ok": len(used),
            "skipped": len(skipped),
            "cos_min": float(np.min(cosines)) if cosines.size else None,
            "cos_max": float(np.max(cosines)) if cosines.size else None,
            "cos_negative": n_negative,
            "near_0_360": n_near_wrap,
            "phase_min_deg": float(np.min(phases)) if phases.size else None,
            "phase_max_deg": float(np.max(phases)) if phases.size else None,
            "cos_plots": len(VIDEOS),
        },
        "by_video": per_video,
    }
    (CAD / "cos_phase_vs_impact_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    for video in VIDEOS:
        plot_one(rows, per_video, video)

    print("видео  ударов  phase_ok  skipped  cos<0  около0/360  cos_min   cos_max")
    for video in VIDEOS:
        vp = video_used(rows, video)
        vc = np.array([float(r["cos_phase"]) for r in vp], float)
        vph = np.array([float(r["phase_deg"]) for r in vp], float)
        neg = int(np.sum(vc < 0.0)) if vc.size else 0
        near = int(np.sum((vph < NEAR_WRAP_DEG)
                          | (vph >= 360.0 - NEAR_WRAP_DEG))) if vph.size else 0
        sv = per_video[video]
        print(f"{video:>6} {sv['impacts_total']:>7} {sv['phase_ok']:>9} "
              f"{sv['skipped']:>8} {neg:>6} {near:>11} "
              f"{vc.min() if vc.size else float('nan'):>8.4f} "
              f"{vc.max() if vc.size else float('nan'):>8.4f}")
    print(f"итого: impacts={len(rows)}, phase_ok={len(used)}, "
          f"skipped={len(skipped)}")
    print(f"cos: {float(np.min(cosines)):.6f}…{float(np.max(cosines)):.6f}; "
          f"cos<0: {n_negative}; около 0/360: {n_near_wrap}")
    if skipped:
        print("пропущенные удары:")
        for r in skipped:
            print(f"  {r['video']} id={r['impact_id']} t={r['t_video']} — {r['reason']}")
    for path in [CAD / "cos_phase_vs_impact.csv",
                 CAD / "cos_phase_vs_impact_summary.json"]:
        assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
    for video in VIDEOS:
        for path in [FIG / f"cos_phase_vs_impact_{video}.svg",
                     PIC / f"cos_phase_vs_impact_{video}.png"]:
            assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
    print("файлы созданы: CSV, JSON, 13 cos SVG, 13 cos PNG")


if __name__ == "__main__":
    main()
