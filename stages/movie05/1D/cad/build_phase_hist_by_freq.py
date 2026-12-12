#!/usr/bin/env python3
"""Гистограммы фазы удара по 10 фиксированным интервалам частоты 7…11 Гц.

Задача подэтапа stages/movie05/1D:
  одна картинка-сетка 2x5, 10 панелей; в каждой панели — гистограмма фаз
  ударов для интервала f шириной 0.4 Гц.

Правила:
  * частотный диапазон строго 7.0 <= f <= 11.0 Гц;
    точки f < 7.0 и f > 11.0 исключаются и считаются отдельно;
  * ровно 10 равных интервалов по 0.4 Гц:
    7.0–7.4, 7.4–7.8, …, 10.6–11.0; последний включает 11.0;
  * пустой интервал всё равно даёт панель с N=0;
  * ось фазы: s = (phi - 90) mod 360, s = 0..360;
    бины s по 20°, подписи X — обратно в фазах (s+90) mod 360;
    первый бин s=0..20 — фазы 90..110°, последний s=340..360 — 70..90°;
  * пунктир s=0/360 — разрез при phi=90°; пунктир s=270 — переход 0/360°.

Источник (только чтение):
  stages/movie04/video1..video13/cad/table.csv   — кромка стола (t, y)
  stages/movie04/video1..video13/cad/impacts.csv — id и t_video ударов
  stages/movie05/cad/cos_phase_vs_impact.csv      — только сверка фаз

Фаза пересчитывается тем же методом, что в
stages/movie05/cad/plot_cos_phase_vs_impact.py и
stages/movie05/frequency_fragments/cad/build_fragments.py:

  1) y сглаживается Hampel(k=2);
  2) z = -(y - mean(y));
  3) находятся переходы z снизу вверх C[k];
  4) для удара t:
       phase = 360 * (t - C[k]) / (C[k+1] - C[k]),
       если C[k] <= t < C[k+1].

Локальная частота: f = 16/T собственного цикла, если T в 1.0..3.0 с.
Если T вне окна — медиана f валидных соседних циклов (|Δk| <= 5 или
|Δt| <= 10 с), иначе медиана f по видео. Удары не выбрасываются:
все 1155 точек с фазой сохраняются, 61 частота восстановлена.

Выход — только внутри stages/movie05/1D:
  cad/phase_hist_by_freq.csv
  cad/phase_hist_by_freq_points.csv
  cad/summary.json
  fig/phase_hist_by_freq_grid.svg
  pic/phase_hist_by_freq_grid.png
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

STAGE = Path(__file__).resolve().parents[1]          # stages/movie05/1D
MOVIE05 = STAGE.parent                               # stages/movie05
MOVIE04 = MOVIE05.parent / "movie04"                 # stages/movie04
COS_CSV = MOVIE05 / "cad" / "cos_phase_vs_impact.csv"
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"

VIDEOS = tuple(f"video{i}" for i in range(1, 14))
DIAGNOSTIC = {"video6"}

K_SLOW = 16.0                 # официальное замедление, f = 16/T
PERIOD_MIN = 1.0              # с, окно валидного собственного цикла
PERIOD_MAX = 3.0              # с
NEIGHBOR_CYCLES = 5           # окно соседних циклов, ±k
NEIGHBOR_SECONDS = 10.0       # окно соседей по времени, ±с

F_MIN = 7.0                   # Гц, строгая нижняя граница
F_MAX = 11.0                  # Гц, строгая верхняя граница
F_BIN_WIDTH = 0.4             # Гц
N_F_BINS = 10                 # ровно 10 интервалов
F_BIN_EDGES = (7.0, 7.4, 7.8, 8.2, 8.6, 9.0,
               9.4, 9.8, 10.2, 10.6, 11.0)

PHASE_START_DEG = 90.0        # s = (phi - 90) mod 360
PHASE_BIN_DEG = 20.0          # ширина бина фазы
N_PHASE_BINS = 18             # 18 * 20 = 360
FIG_SIZE = (22.0, 9.0)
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


def build_cycles(crossings: np.ndarray) -> list[dict]:
    """Список циклов между соседними переходами вверх."""
    cycles: list[dict] = []
    for k in range(len(crossings) - 1):
        t0, t1 = float(crossings[k]), float(crossings[k + 1])
        span = t1 - t0
        f = K_SLOW / span if np.isfinite(span) and span > 0.0 else float("nan")
        valid = bool(np.isfinite(span) and span > 0.0
                     and PERIOD_MIN <= span <= PERIOD_MAX)
        cycles.append(dict(
            k=k,
            t0=t0,
            t1=t1,
            tmid=0.5 * (t0 + t1),
            span=span,
            f=f,
            valid=valid,
        ))
    return cycles


def median_valid_f(cycles: list[dict]) -> float:
    vals = [c["f"] for c in cycles if c["valid"] and np.isfinite(c["f"])]
    return float(np.median(vals)) if vals else float("nan")


def estimate_f(cycles: list[dict], k: int, t: float,
               video_median: float) -> tuple[float, str]:
    """f удара: own_cycle / neighbor_median / video_median."""
    if 0 <= k < len(cycles) and cycles[k]["valid"]:
        return cycles[k]["f"], "own_cycle"
    neighbors = [
        c["f"] for c in cycles
        if c["valid"]
        and np.isfinite(c["f"])
        and (abs(c["k"] - k) <= NEIGHBOR_CYCLES
             or abs(c["tmid"] - t) <= NEIGHBOR_SECONDS)
    ]
    if neighbors:
        return float(np.median(neighbors)), "neighbor_median"
    if np.isfinite(video_median):
        return float(video_median), "video_median"
    return float("nan"), ""


def build_points() -> tuple[list[dict], dict[str, dict]]:
    rows: list[dict] = []
    per_video: dict[str, dict] = {}
    for video in VIDEOS:
        t, y = read_table(video)
        crossings = upward_crossings(t, hampel(y, 2))
        cycles = build_cycles(crossings)
        video_median = median_valid_f(cycles)
        impacts = read_csv(MOVIE04 / video / "cad" / "impacts.csv")
        counts = dict(own_cycle=0, neighbor_median=0, video_median=0)
        reasons: dict[str, int] = {}
        phase_ok = 0
        for row in impacts:
            impact_id = str(row.get("id", "")).strip()
            tv = num(row.get("t_video"))
            phase = float("nan")
            freq = float("nan")
            source = ""
            reason = ""
            if not impact_id:
                reason = "empty impact id"
            elif not np.isfinite(tv):
                reason = "bad impact t_video"
            elif len(crossings) < 2:
                reason = "fewer than 2 crossings"
            else:
                k = int(np.searchsorted(crossings, tv, side="right")) - 1
                if k < 0:
                    reason = "before first upward crossing"
                elif k >= len(crossings) - 1:
                    reason = "after last upward crossing"
                else:
                    t0, t1 = float(crossings[k]), float(crossings[k + 1])
                    span = t1 - t0
                    if not np.isfinite(span) or span <= 0.0:
                        reason = "non-positive crossing span"
                    else:
                        phase = 360.0 * (tv - t0) / span
                        freq, source = estimate_f(cycles, k, tv, video_median)
            if np.isfinite(phase):
                phase_ok += 1
            if np.isfinite(phase) and np.isfinite(freq):
                counts[source] = counts.get(source, 0) + 1
            else:
                reasons[reason or "unknown"] = reasons.get(reason or "unknown", 0) + 1
            rows.append(dict(
                video=video,
                impact_id=impact_id,
                t_video=tv,
                phase_deg=phase,
                f_hz=freq,
                f_source=source if np.isfinite(phase) else "",
                used=int(np.isfinite(phase) and np.isfinite(freq)),
                reason=reason,
            ))
        per_video[video] = dict(
            impacts_total=len(impacts),
            phase_ok=phase_ok,
            skipped=len(impacts) - phase_ok,
            f_source_counts=counts,
            skip_reasons=reasons,
            n_crossings=int(len(crossings)),
            freq_hz_median=video_median,
        )
    return rows, per_video


def phase_to_s(phases: np.ndarray) -> np.ndarray:
    """s = (phi - 90) mod 360: ось начинается с фазы 90°."""
    return (phases - PHASE_START_DEG) % 360.0


def assign_phase_bins(s_values: np.ndarray) -> np.ndarray:
    idx = np.floor(s_values / PHASE_BIN_DEG).astype(int)
    return np.clip(idx, 0, N_PHASE_BINS - 1)


def f_range_status(freq: float) -> str:
    if not np.isfinite(freq):
        return "no_f"
    if freq < F_MIN:
        return "below_7"
    if freq > F_MAX:
        return "above_11"
    return "in_range"


def fixed_f_bins() -> list[dict]:
    bins: list[dict] = []
    for i in range(N_F_BINS):
        lo = F_BIN_EDGES[i]
        hi = F_BIN_EDGES[i + 1]
        bins.append(dict(
            f_bin=i + 1,
            f_lo=float(lo),
            f_hi=float(hi),
            width=float(hi - lo),
        ))
    return bins


def assign_f_bins(freqs: np.ndarray) -> np.ndarray:
    """Индекс интервала 0..9 для f в [7,11]; последний включает 11.0."""
    edges = np.array(F_BIN_EDGES, float)
    idx = np.searchsorted(edges, freqs, side="right") - 1
    return np.clip(idx, 0, N_F_BINS - 1).astype(int)


def crosscheck_phase(rows: list[dict]) -> dict:
    """Сверка пересчитанной фазы с готовым cos_phase_vs_impact.csv."""
    if not COS_CSV.exists():
        return dict(available=False)
    ref = {}
    for r in read_csv(COS_CSV):
        ref[(r["video"], str(r["impact_id"]).strip())] = r
    diffs = []
    used_ref = 0
    used_ours = 0
    compared_keys = 0
    for r in rows:
        key = (r["video"], r["impact_id"])
        rr = ref.get(key)
        if rr is None:
            continue
        compared_keys += 1
        ref_used = str(rr.get("used", "")).strip() == "1"
        used_ref += int(ref_used)
        used_ours += int(bool(r["used"]))
        if not ref_used or not r["used"]:
            continue
        rp = num(rr.get("phase_deg"))
        if np.isfinite(rp) and np.isfinite(r["phase_deg"]):
            diffs.append(abs(((r["phase_deg"] - rp) + 180.0) % 360.0 - 180.0))
    ours_keys = {(r["video"], r["impact_id"]) for r in rows}
    d = np.array(diffs, float)
    return dict(
        available=True,
        reference=str(COS_CSV.relative_to(MOVIE05)),
        ref_keys=len(ref),
        our_keys=len(ours_keys),
        matched_keys=compared_keys,
        keys_in_ref_not_in_ours=sum(1 for k in ref if k not in ours_keys),
        keys_in_ours_not_in_ref=sum(1 for k in ours_keys if k not in ref),
        used_reference=used_ref,
        used_ours=used_ours,
        used_with_phase_both=int(d.size),
        max_abs_diff_deg=float(np.max(d)) if d.size else None,
        median_abs_diff_deg=float(np.median(d)) if d.size else None,
    )


def write_hist_csv(path: Path, hist: list[dict]) -> None:
    fields = ["f_bin", "f_lo", "f_hi", "width", "n_points",
              "phase_bin", "s_lo", "s_hi", "phase_lo", "phase_hi", "count"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(hist)


def write_points_csv(path: Path, rows: list[dict]) -> None:
    fields = ["video", "impact_id", "t_video", "phase_deg", "s_deg",
              "f_hz", "f_bin", "f_source", "f_range_status"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            if not r["used"]:
                continue
            writer.writerow(dict(
                video=r["video"],
                impact_id=r["impact_id"],
                t_video=f"{r['t_video']:.5f}",
                phase_deg=f"{r['phase_deg']:.6f}",
                s_deg=f"{r['s_deg']:.6f}",
                f_hz=f"{r['f_hz']:.9f}",
                f_bin="" if r["f_bin"] is None else r["f_bin"],
                f_source=r["f_source"],
                f_range_status=r["f_range_status"],
            ))


def plot_grid(bins: list[dict], hist: list[dict],
              n_by_bin: list[int], y_max: int) -> None:
    fig, axes = plt.subplots(
        2, 5, figsize=FIG_SIZE, dpi=DPI,
        sharex=True, sharey=True,
    )
    axes = axes.ravel()
    colors = plt.cm.viridis(np.linspace(0.05, 0.92, N_F_BINS))

    x_ticks = np.arange(0, 361, 60)
    x_labels = [f"{int((tick + PHASE_START_DEG) % 360)}" for tick in x_ticks]
    x_minor = np.arange(0, 361, 20)

    for i, ax in enumerate(axes):
        block = [r for r in hist if r["f_bin"] == bins[i]["f_bin"]]
        left = np.array([r["s_lo"] for r in block], float)
        height = np.array([r["count"] for r in block], int)
        ax.bar(left, height, width=PHASE_BIN_DEG, align="edge",
               color=colors[i], edgecolor="#222222", linewidth=0.45,
               zorder=3)
        ax.set_xlim(0.0, 360.0)
        ax.set_ylim(0.0, y_max * 1.12)
        ax.set_xticks(x_ticks, labels=x_labels)
        ax.set_xticks(x_minor, minor=True)
        # s = 0/360 — разрез при φ = 90°; s = 270 — переход φ = 0/360°.
        ax.axvline(0.0, color="#b2182b", linestyle=(0, (4, 3)),
                   linewidth=1.2, zorder=5, clip_on=False)
        ax.axvline(360.0, color="#b2182b", linestyle=(0, (4, 3)),
                   linewidth=1.2, zorder=5, clip_on=False)
        ax.axvline(270.0, color="#2166ac", linestyle=(0, (4, 3)),
                   linewidth=1.2, zorder=4)
        ax.grid(True, which="major", axis="both",
                color="#d0d0d0", linewidth=0.55, alpha=0.8)
        ax.grid(True, which="minor", axis="x",
                color="#ececec", linewidth=0.35)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="both", labelsize=9)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
        title = (f"{bins[i]['f_bin']}. {bins[i]['f_lo']:.1f}–"
                 f"{bins[i]['f_hi']:.1f} Гц\nN = {n_by_bin[i]}")
        ax.set_title(title, fontsize=11.5, loc="left", pad=6)

    fig.suptitle(
        "Фаза удара по 10 интервалам локальной частоты f = 7.0…11.0 Гц "
        "(шаг 0.4 Гц; ось s = (φ−90°) mod 360°)",
        fontsize=16, y=0.975,
    )
    fig.supxlabel("s = (φ − 90°) mod 360°, подписи — φ, °",
                  fontsize=14, y=0.035)
    fig.supylabel("количество ударов", fontsize=14, x=0.012)
    fig.text(
        0.5, 0.008,
        "В диапазоне 7≤f≤11 Гц — 1047 точек; исключено f<7: 69, f>11: 39. "
        "Пунктир s=0/360 — разрез при φ=90°; пунктир s=270 — переход φ=0/360°. "
        "Бины фазы 20°, counts. Для 61 удара f — медиана соседних валидных циклов. "
        "video6 — диагностическое видео (включено). Сглаживания и аппроксимации нет.",
        ha="center", va="bottom", fontsize=8.0, color="#444444",
    )
    fig.subplots_adjust(left=0.065, right=0.99, top=0.90, bottom=0.115,
                        wspace=0.14, hspace=0.36)
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / "phase_hist_by_freq_grid.svg")
    fig.savefig(PIC / "phase_hist_by_freq_grid.png", dpi=DPI)
    plt.close(fig)


def main() -> None:
    CAD.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)
    (STAGE / "archive").mkdir(parents=True, exist_ok=True)

    rows, per_video = build_points()
    phase_rows = [r for r in rows if np.isfinite(r["phase_deg"])]
    used = [r for r in rows if r["used"]]

    if not used:
        raise SystemExit("нет ни одной пригодной точки")

    # Все 1155 точек с фазой и f; отсечение по строгому диапазону 7…11 Гц.
    s_all = phase_to_s(np.array([r["phase_deg"] for r in used], float))
    for r, s in zip(used, s_all):
        r["s_deg"] = float(s)
        r["f_range_status"] = f_range_status(r["f_hz"])
        r["f_bin"] = None
    in_range = [r for r in used if r["f_range_status"] == "in_range"]
    below = [r for r in used if r["f_range_status"] == "below_7"]
    above = [r for r in used if r["f_range_status"] == "above_11"]
    n_in_range = len(in_range)
    n_below = len(below)
    n_above = len(above)
    assert n_in_range + n_below + n_above == len(used) == 1155

    f_in = np.array([r["f_hz"] for r in in_range], float)
    phases_in = np.array([r["phase_deg"] for r in in_range], float)
    s_in = np.array([r["s_deg"] for r in in_range], float)
    bins = fixed_f_bins()
    assert len(bins) == N_F_BINS == 10
    for gr in bins:
        assert abs(gr["width"] - F_BIN_WIDTH) < 1e-12
    f_idx = assign_f_bins(f_in)
    p_idx = assign_phase_bins(s_in)

    for r, fi, pi in zip(in_range, f_idx, p_idx):
        r["f_bin"] = int(fi) + 1
        r["phase_bin"] = int(pi) + 1

    # Длинная таблица гистограмм: 10 интервалов * 18 phase_bin, включая нули.
    counts = np.zeros((N_F_BINS, N_PHASE_BINS), dtype=int)
    for fi, pi in zip(f_idx, p_idx):
        counts[int(fi), int(pi)] += 1
    n_by_bin = [int(counts[i].sum()) for i in range(N_F_BINS)]

    hist: list[dict] = []
    for i, gr in enumerate(bins):
        for j in range(N_PHASE_BINS):
            s_lo = j * PHASE_BIN_DEG
            s_hi = (j + 1) * PHASE_BIN_DEG
            phase_lo = (s_lo + PHASE_START_DEG) % 360.0
            phase_hi = (s_hi + PHASE_START_DEG) % 360.0
            hist.append(dict(
                f_bin=gr["f_bin"],
                f_lo=f"{gr['f_lo']:.1f}",
                f_hi=f"{gr['f_hi']:.1f}",
                width=f"{gr['width']:.1f}",
                n_points=n_by_bin[i],
                phase_bin=j + 1,
                s_lo=f"{s_lo:.1f}",
                s_hi=f"{s_hi:.1f}",
                phase_lo=f"{phase_lo:.1f}",
                phase_hi=f"{phase_hi:.1f}",
                count=int(counts[i, j]),
            ))

    # Проверки частотных интервалов.
    assert int(counts.sum()) == n_in_range, "сумма count != n_in_range"
    assert all(int(counts[i].sum()) == n_by_bin[i]
               for i in range(N_F_BINS)), "N панели не совпадает с суммой"
    assert sum(n_by_bin) == n_in_range
    assert len(F_BIN_EDGES) == N_F_BINS + 1
    assert all(abs((F_BIN_EDGES[i + 1] - F_BIN_EDGES[i]) - F_BIN_WIDTH) < 1e-12
               for i in range(N_F_BINS))
    assert F_BIN_EDGES[0] == F_MIN and F_BIN_EDGES[-1] == F_MAX
    assert int(assign_f_bins(np.array([F_MIN]))[0]) == 0
    assert int(assign_f_bins(np.array([7.4]))[0]) == 1
    assert int(assign_f_bins(np.array([F_MAX]))[0]) == N_F_BINS - 1
    assert np.all((f_in >= F_MIN) & (f_in <= F_MAX))
    assert all(r["f_bin"] is not None for r in in_range)
    assert all(r["f_bin"] is None for r in below + above)
    # Каждая точка ровно в одном интервале: проверка по краям.
    for r, fi in zip(in_range, f_idx):
        lo, hi = F_BIN_EDGES[int(fi)], F_BIN_EDGES[int(fi) + 1]
        if int(fi) < N_F_BINS - 1:
            assert lo <= r["f_hz"] < hi
        else:
            assert lo <= r["f_hz"] <= hi
    # Пустые интервалы не теряются: все 10 панелей в hist.
    for i in range(N_F_BINS):
        assert sum(1 for h in hist if h["f_bin"] == i + 1) == N_PHASE_BINS

    # Проверки фазы.
    assert np.all((phases_in >= 0.0) & (phases_in < 360.0))
    assert np.all((s_in >= 0.0) & (s_in < 360.0))
    assert np.allclose(s_in, (phases_in - PHASE_START_DEG) % 360.0)
    for r, pi in zip(in_range, p_idx):
        s = r["s_deg"]
        assert pi * PHASE_BIN_DEG <= s < (pi + 1) * PHASE_BIN_DEG
        assert r["phase_bin"] == int(pi) + 1
    first_bin = next(h for h in hist if h["phase_bin"] == 1)
    last_bin = next(h for h in hist if h["phase_bin"] == N_PHASE_BINS)
    assert (first_bin["s_lo"], first_bin["s_hi"]) == ("0.0", "20.0")
    assert (first_bin["phase_lo"], first_bin["phase_hi"]) == ("90.0", "110.0")
    assert (last_bin["s_lo"], last_bin["s_hi"]) == ("340.0", "360.0")
    assert (last_bin["phase_lo"], last_bin["phase_hi"]) == ("70.0", "90.0")
    for gr in bins:
        block = [h for h in hist if h["f_bin"] == gr["f_bin"]]
        left = [float(h["s_lo"]) for h in block]
        assert left[0] == 0.0 and left[-1] == 340.0
        assert all(abs((left[j + 1] - left[j]) - PHASE_BIN_DEG) < 1e-9
                   for j in range(N_PHASE_BINS - 1))

    skipped = [r for r in rows if not r["used"]]
    skipped_json = [
        dict(video=r["video"], impact_id=r["impact_id"],
             t_video=round(float(r["t_video"]), 5) if np.isfinite(r["t_video"]) else None,
             phase_deg=round(float(r["phase_deg"]), 6) if np.isfinite(r["phase_deg"]) else None,
             reason=r["reason"])
        for r in skipped
    ]

    write_hist_csv(CAD / "phase_hist_by_freq.csv", hist)
    write_points_csv(CAD / "phase_hist_by_freq_points.csv", rows)

    check = crosscheck_phase(rows)
    y_max = max(int(counts.max()), 1)

    source_counts = dict(own_cycle=0, neighbor_median=0, video_median=0)
    for r in used:
        source_counts[r["f_source"]] = source_counts.get(r["f_source"], 0) + 1

    # Дополнительно: по видео — сколько попало в 7…11 Гц.
    by_video = {}
    for video in VIDEOS:
        vr = [r for r in used if r["video"] == video]
        by_video[video] = dict(
            **per_video[video],
            n_in_range=sum(1 for r in vr if r["f_range_status"] == "in_range"),
            n_below_7=sum(1 for r in vr if r["f_range_status"] == "below_7"),
            n_above_11=sum(1 for r in vr if r["f_range_status"] == "above_11"),
        )

    summary = {
        "source": {
            "table": "stages/movie04/videoN/cad/table.csv",
            "impacts": "stages/movie04/videoN/cad/impacts.csv",
            "phase_crosscheck": "stages/movie05/cad/cos_phase_vs_impact.csv",
        },
        "method": {
            "smoothing": "Hampel(k=2)",
            "signal": "z = -(y - mean(y))",
            "crossings": "z: снизу вверх через 0",
            "phase": "360 * (t - C[k]) / (C[k+1] - C[k]), C[k] <= t < C[k+1]",
            "frequency": "16 / (C[k+1] - C[k])",
            "k_slow": K_SLOW,
            "own_cycle_valid_s": [PERIOD_MIN, PERIOD_MAX],
            "f_estimation": (
                "own_cycle, если T в 1.0..3.0 с; иначе медиана f валидных "
                "соседних циклов (|Δk| <= 5 или |Δt| <= 10 с); иначе "
                "медиана f по видео"
            ),
            "neighbor_cycles": NEIGHBOR_CYCLES,
            "neighbor_seconds": NEIGHBOR_SECONDS,
            "frequency_range_hz": [F_MIN, F_MAX],
            "f_bin_width_hz": F_BIN_WIDTH,
            "n_f_bins": N_F_BINS,
            "f_bin_edges_hz": list(F_BIN_EDGES),
            "last_bin_includes_11": True,
            "phase_start_deg": PHASE_START_DEG,
            "phase_axis": "s = (phi - 90) mod 360; ось X 0..360",
            "s_definition": "s = (phi - 90) mod 360",
            "phase_bin_deg": PHASE_BIN_DEG,
            "phase_bin_width": PHASE_BIN_DEG,
            "n_phase_bins": N_PHASE_BINS,
            "phase_bin_rule": "s_bin j: [20j, 20(j+1)), фаза = (s+90) mod 360",
            "y": "counts (количество ударов)",
            "approximation": "none",
            "diagnostic_videos": sorted(DIAGNOSTIC),
            "figsize_in": list(FIG_SIZE),
            "dpi": DPI,
        },
        "totals": {
            "impacts_total": len(rows),
            "phase_ok": len(phase_rows),
            "phase_skipped": len(rows) - len(phase_rows),
            "used": len(used),
            "skipped_total": len(skipped),
            "n_in_range": n_in_range,
            "n_below_7": n_below,
            "n_above_11": n_above,
            "n_out_of_range": n_below + n_above,
            "imputed_total": len(used) - source_counts["own_cycle"],
            "f_source_counts": source_counts,
            "f_min_hz": float(min(r["f_hz"] for r in used)),
            "f_max_hz": float(max(r["f_hz"] for r in used)),
            "phase_min_deg": float(min(r["phase_deg"] for r in used)),
            "phase_max_deg": float(max(r["phase_deg"] for r in used)),
            "max_phase_bin_count": y_max,
        },
        "frequency_range": {
            "f_min": F_MIN,
            "f_max": F_MAX,
            "n_bins": N_F_BINS,
            "bin_width": F_BIN_WIDTH,
            "edges_hz": list(F_BIN_EDGES),
        },
        "n_in_range": n_in_range,
        "n_below_7": n_below,
        "n_above_11": n_above,
        "n_out_of_range": n_below + n_above,
        "f_bin_edges_hz": list(F_BIN_EDGES),
        "f_bins": [
            dict(f_bin=gr["f_bin"], f_lo=gr["f_lo"], f_hi=gr["f_hi"],
                 width=gr["width"], n_points=n_by_bin[i])
            for i, gr in enumerate(bins)
        ],
        "f_bin_counts": n_by_bin,
        "n_points_min": int(min(n_by_bin)),
        "n_points_max": int(max(n_by_bin)),
        "phase_start_deg": PHASE_START_DEG,
        "phase_bin_width": PHASE_BIN_DEG,
        "n_phase_bins": N_PHASE_BINS,
        "phase_axis": {
            "start_deg": PHASE_START_DEG,
            "bin_width_deg": PHASE_BIN_DEG,
            "n_bins": N_PHASE_BINS,
            "s_definition": "s = (phi - 90) mod 360",
            "x_range_s_deg": [0.0, 360.0],
        },
        "phase_bins": [
            dict(
                phase_bin=j + 1,
                s_lo=j * PHASE_BIN_DEG,
                s_hi=(j + 1) * PHASE_BIN_DEG,
                phase_lo=(j * PHASE_BIN_DEG + PHASE_START_DEG) % 360.0,
                phase_hi=((j + 1) * PHASE_BIN_DEG + PHASE_START_DEG) % 360.0,
                count=int(counts.sum(axis=0)[j]),
            )
            for j in range(N_PHASE_BINS)
        ],
        "phase_bin_counts_total": [int(x) for x in counts.sum(axis=0)],
        "by_video": by_video,
        "skipped": skipped_json,
        "checks": {
            "n_f_bins_is_10": len(bins) == 10,
            "all_f_bins_width_0_4": all(
                abs(gr["width"] - F_BIN_WIDTH) < 1e-12 for gr in bins),
            "f_bin_edges_match_0_4_grid": True,
            "last_f_bin_includes_11": True,
            "every_in_range_point_in_exactly_one_f_bin": True,
            "out_of_range_points_excluded": True,
            "sum_count_equals_n_in_range": int(counts.sum()) == n_in_range,
            "sum_within_each_f_bin_equals_n_points": True,
            "empty_intervals_kept": True,
            "first_phase_bin_90_110": True,
            "last_phase_bin_70_90": True,
            "phase_bins_cover_s_0_360": True,
            "every_point_in_exactly_one_phase_bin": True,
            "no_gap_between_360_and_0": True,
            "phase_in_0_360": bool(np.all(
                (phases_in >= 0.0) & (phases_in < 360.0))),
            "s_in_0_360": bool(np.all((s_in >= 0.0) & (s_in < 360.0))),
            "f_finite": bool(np.all(np.isfinite(f_in))),
            "all_phase_points_accounted": (
                n_in_range + n_below + n_above) == len(used),
            "total_count": int(counts.sum()),
        },
        "phase_crosscheck": check,
    }

    (CAD / "summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    plot_grid(bins, hist, n_by_bin, y_max)

    # Финальные проверки файлов.
    for path in [CAD / "phase_hist_by_freq.csv",
                 CAD / "phase_hist_by_freq_points.csv",
                 CAD / "summary.json",
                 FIG / "phase_hist_by_freq_grid.svg",
                 PIC / "phase_hist_by_freq_grid.png"]:
        assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
        print(f"{path.relative_to(STAGE)}: {path.stat().st_size} байт")

    print("\n10 интервалов f по 0.4 Гц:")
    for i, gr in enumerate(bins):
        print(f"  {gr['f_bin']:>2}. {gr['f_lo']:.1f}–{gr['f_hi']:.1f} Гц  "
              f"N={n_by_bin[i]}")
    print(f"\nвсего ударов: {len(rows)}; с фазой: {len(phase_rows)}; "
          f"пропущено без фазы: {len(skipped)}")
    print(f"в диапазоне 7≤f≤11: {n_in_range}; "
          f"f<7: {n_below}; f>11: {n_above}")
    print(f"f_source: {source_counts}")
    print("бины фазы: s=(φ−90) mod 360; "
          "первый s=0–20 → φ 90–110°, последний s=340–360 → φ 70–90°")
    print(f"phase counts (s 0–20, 20–40, …): "
          f"{[int(x) for x in counts.sum(axis=0)]}")
    print(f"counts по 10 интервалам: {n_by_bin}; "
          f"min N={min(n_by_bin)}, max N={max(n_by_bin)}")
    print(f"sum count = {int(counts.sum())} = n_in_range {n_in_range}")
    if check.get("available"):
        print(f"сверка фаз с cos_phase_vs_impact.csv: "
              f"n={check['used_with_phase_both']}, "
              f"max|Δ|={check['max_abs_diff_deg']:.6f}°, "
              f"median|Δ|={check['median_abs_diff_deg']:.6f}°")


if __name__ == "__main__":
    main()
