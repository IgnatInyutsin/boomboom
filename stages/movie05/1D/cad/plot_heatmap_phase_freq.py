#!/usr/bin/env python3
"""2D heatmap фаза–частота: все удары и 1T-удары, фаза 0 в центре.

1T-критерий (по соседним ударам, а не по готовым сериям):
  для каждого видео удары сортируются по t_video;
  для соседних i, i+1:
      dt = t[i+1] - t[i]
      T_avg = (16/f[i] + 16/f[i+1]) / 2
      ratio = dt / T_avg
  интервал 1T, если |ratio - 1| <= 0.10;
  удар 1T, если он входит хотя бы в один 1T-интервал (начало или конец).

Heatmap (только heatmap; гистограммы не меняются):
  X: f = 7…11 Гц, 16 бинов по 0.25 Гц (последний включает 11.0);
  Y: phase_signed = ((phi + 180) mod 360) - 180, диапазон -180…+180;
     24 бина по 15°: -180,-165,...,-15,0,15,...,180;
     0 — ровно в центре оси, на 0 пунктирная линия;
     края ±180 — границы круга, тоже пунктиром;
  цвет — counts; нулевые ячейки белые.

Вход (только чтение):
  cad/phase_hist_by_freq_points.csv — 1155 точек с video, impact_id,
  t_video, phase_deg, f_hz, f_source, f_range_status.

Выход (только stages/movie05/1D):
  cad/heatmap_phase_freq.csv
  cad/heatmap_phase_freq_points.csv
  cad/heatmap_phase_freq_intervals.csv
  cad/heatmap_phase_freq_summary.json
  fig/heatmap_phase_freq_all.svg
  fig/heatmap_phase_freq_1t.svg
  fig/heatmap_phase_freq_all_vs_1t.svg
  pic/*.png
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

STAGE = Path(__file__).resolve().parents[1]          # stages/movie05/1D
CAD = STAGE / "cad"
FIG = STAGE / "fig"
PIC = STAGE / "pic"
POINTS_IN = CAD / "phase_hist_by_freq_points.csv"

F_MIN = 7.0
F_MAX = 11.0
F_BIN_WIDTH = 0.25
N_F_BINS = 16

PHASE_SIGNED_MIN = -180.0
PHASE_SIGNED_MAX = 180.0
PHASE_BIN_DEG = 15.0
N_PHASE_BINS = 24

ONE_T_TOL = 0.10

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


def read_points() -> list[dict]:
    with open(POINTS_IN, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        phase = float(r["phase_deg"])
        out.append(dict(
            video=r["video"],
            impact_id=str(r["impact_id"]).strip(),
            t_video=float(r["t_video"]),
            phase_deg=phase,
            phase_signed=float(((phase + 180.0) % 360.0) - 180.0),
            f_hz=float(r["f_hz"]),
            f_source=r.get("f_source", ""),
            f_range_status=r.get("f_range_status", ""),
        ))
    return out


def add_1t_flags(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Считает соседние интервалы, ratio, флаги 1T по видео."""
    by_video: dict[str, list[dict]] = {}
    for r in rows:
        by_video.setdefault(r["video"], []).append(r)

    intervals: list[dict] = []
    flagged: set[tuple[str, str]] = set()
    per_point_prev: dict[tuple[str, str], float] = {}
    per_point_next: dict[tuple[str, str], float] = {}

    for video in sorted(by_video, key=lambda v: int(v[5:])):
        rs = sorted(by_video[video], key=lambda r: (r["t_video"], r["impact_id"]))
        for a, b in zip(rs, rs[1:]):
            dt = b["t_video"] - a["t_video"]
            t_avg = (16.0 / a["f_hz"] + 16.0 / b["f_hz"]) / 2.0
            ratio = dt / t_avg if np.isfinite(t_avg) and t_avg > 0 else float("nan")
            is_1t = bool(np.isfinite(ratio) and abs(ratio - 1.0) <= ONE_T_TOL)
            ka = (video, a["impact_id"])
            kb = (video, b["impact_id"])
            per_point_next[ka] = ratio
            per_point_prev[kb] = ratio
            intervals.append(dict(
                video=video,
                impact_id_a=a["impact_id"],
                impact_id_b=b["impact_id"],
                t_a=a["t_video"],
                t_b=b["t_video"],
                dt=dt,
                T_avg=t_avg,
                ratio=ratio,
                is_1t=int(is_1t),
            ))
            if is_1t:
                flagged.add(ka)
                flagged.add(kb)

    for r in rows:
        key = (r["video"], r["impact_id"])
        r["is_1t"] = int(key in flagged)
        r["ratio_prev"] = per_point_prev.get(key, float("nan"))
        r["ratio_next"] = per_point_next.get(key, float("nan"))
    return rows, intervals


def heat_bins() -> tuple[list[dict], list[dict]]:
    f_bins = []
    for i in range(N_F_BINS):
        lo = F_MIN + i * F_BIN_WIDTH
        hi = F_MIN + (i + 1) * F_BIN_WIDTH
        f_bins.append(dict(f_bin=i + 1, f_lo=float(lo), f_hi=float(hi)))
    phase_bins = []
    for j in range(N_PHASE_BINS):
        lo = PHASE_SIGNED_MIN + j * PHASE_BIN_DEG
        hi = PHASE_SIGNED_MIN + (j + 1) * PHASE_BIN_DEG
        phase_bins.append(dict(
            phase_bin=j + 1,
            phase_signed_lo=float(lo),
            phase_signed_hi=float(hi),
        ))
    return f_bins, phase_bins


def assign_bins(rows: list[dict], f_bins: list[dict],
                phase_bins: list[dict]) -> list[dict]:
    f_edges = np.array([b["f_lo"] for b in f_bins] + [f_bins[-1]["f_hi"]], float)
    p_edges = np.array([b["phase_signed_lo"] for b in phase_bins]
                       + [phase_bins[-1]["phase_signed_hi"]], float)
    for r in rows:
        r["in_range"] = int(F_MIN <= r["f_hz"] <= F_MAX)
        r["heat_f_bin"] = None
        r["phase_bin"] = None
        if r["in_range"]:
            fi = int(np.searchsorted(f_edges, r["f_hz"], side="right") - 1)
            fi = min(max(fi, 0), N_F_BINS - 1)
            pj = int(np.searchsorted(p_edges, r["phase_signed"], side="right") - 1)
            pj = min(max(pj, 0), N_PHASE_BINS - 1)
            r["heat_f_bin"] = fi + 1
            r["phase_bin"] = pj + 1
    return rows


def counts_matrices(rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    all_counts = np.zeros((N_PHASE_BINS, N_F_BINS), dtype=int)
    one_counts = np.zeros((N_PHASE_BINS, N_F_BINS), dtype=int)
    for r in rows:
        if not r["in_range"]:
            continue
        i = int(r["heat_f_bin"]) - 1
        j = int(r["phase_bin"]) - 1
        all_counts[j, i] += 1
        if r["is_1t"]:
            one_counts[j, i] += 1
    return all_counts, one_counts


def write_heatmap_csv(path: Path, f_bins: list[dict], phase_bins: list[dict],
                      all_counts: np.ndarray, one_counts: np.ndarray) -> None:
    fields = ["selection", "f_bin", "f_lo", "f_hi",
              "phase_bin", "phase_signed_lo", "phase_signed_hi", "count"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for selection, matrix in (("all", all_counts), ("1t", one_counts)):
            for i, fb in enumerate(f_bins):
                for j, pb in enumerate(phase_bins):
                    writer.writerow(dict(
                        selection=selection,
                        f_bin=fb["f_bin"],
                        f_lo=f"{fb['f_lo']:.2f}",
                        f_hi=f"{fb['f_hi']:.2f}",
                        phase_bin=pb["phase_bin"],
                        phase_signed_lo=f"{pb['phase_signed_lo']:.0f}",
                        phase_signed_hi=f"{pb['phase_signed_hi']:.0f}",
                        count=int(matrix[j, i]),
                    ))


def write_points_csv(path: Path, rows: list[dict]) -> None:
    fields = ["video", "impact_id", "t_video", "phase_deg", "phase_signed",
              "f_hz", "is_1t", "ratio_prev", "ratio_next", "in_range",
              "heat_f_bin", "phase_bin"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for r in rows:
            writer.writerow(dict(
                video=r["video"],
                impact_id=r["impact_id"],
                t_video=f"{r['t_video']:.5f}",
                phase_deg=f"{r['phase_deg']:.6f}",
                phase_signed=f"{r['phase_signed']:.6f}",
                f_hz=f"{r['f_hz']:.9f}",
                is_1t=int(r["is_1t"]),
                ratio_prev="" if not np.isfinite(r["ratio_prev"])
                else f"{r['ratio_prev']:.6f}",
                ratio_next="" if not np.isfinite(r["ratio_next"])
                else f"{r['ratio_next']:.6f}",
                in_range=int(r["in_range"]),
                heat_f_bin="" if r["heat_f_bin"] is None else r["heat_f_bin"],
                phase_bin="" if r["phase_bin"] is None else r["phase_bin"],
            ))


def write_intervals_csv(path: Path, intervals: list[dict]) -> None:
    fields = ["video", "impact_id_a", "impact_id_b", "t_a", "t_b",
              "dt", "T_avg", "ratio", "is_1t"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for r in intervals:
            writer.writerow(dict(
                video=r["video"],
                impact_id_a=r["impact_id_a"],
                impact_id_b=r["impact_id_b"],
                t_a=f"{r['t_a']:.5f}",
                t_b=f"{r['t_b']:.5f}",
                dt=f"{r['dt']:.5f}",
                T_avg=f"{r['T_avg']:.6f}",
                ratio=f"{r['ratio']:.6f}",
                is_1t=int(r["is_1t"]),
            ))


def style_heat_axis(ax, title: str) -> None:
    ax.set_xlim(F_MIN, F_MAX)
    ax.set_ylim(PHASE_SIGNED_MIN, PHASE_SIGNED_MAX)
    ax.set_xticks(np.arange(7.0, 11.01, 0.5))
    ax.set_xticks(np.arange(7.0, 11.01, F_BIN_WIDTH), minor=True)
    y_ticks = np.arange(-180.0, 180.01, 45.0)
    ax.set_yticks(y_ticks, labels=[f"{int(t)}" for t in y_ticks])
    ax.set_yticks(np.arange(-180.0, 180.01, PHASE_BIN_DEG), minor=True)
    ax.tick_params(axis="both", labelsize=9)
    ax.set_xlabel("f, Гц", fontsize=11)
    ax.set_ylabel("фаза φ, ° (знаковая: ((φ+180) mod 360) − 180)",
                  fontsize=10)
    ax.set_title(title, fontsize=12, loc="left", pad=8)
    # 0 — ровно в центре; ±180 — границы круга.
    ax.axhline(0.0, color="#2166ac", linestyle=(0, (4, 3)),
               linewidth=1.4, zorder=4)
    ax.axhline(PHASE_SIGNED_MIN, color="#b2182b", linestyle=(0, (4, 3)),
               linewidth=1.2, zorder=4, clip_on=False)
    ax.axhline(PHASE_SIGNED_MAX, color="#b2182b", linestyle=(0, (4, 3)),
               linewidth=1.2, zorder=4, clip_on=False)


def draw_heat(ax, matrix: np.ndarray, title: str):
    masked = np.ma.masked_where(matrix == 0, matrix)
    cmap = plt.cm.viridis.copy()
    cmap.set_bad("white")
    vmax = max(int(matrix.max()), 1)
    im = ax.imshow(
        masked, origin="lower", aspect="auto",
        extent=[F_MIN, F_MAX, PHASE_SIGNED_MIN, PHASE_SIGNED_MAX],
        cmap=cmap, vmin=0, vmax=vmax, interpolation="nearest",
        zorder=2,
    )
    style_heat_axis(ax, title)
    return im


def plot_single(matrix: np.ndarray, title: str, svg: Path, png: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.0, 8.0), dpi=DPI)
    im = draw_heat(ax, matrix, title)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("количество ударов", fontsize=10)
    fig.tight_layout()
    fig.savefig(svg)
    fig.savefig(png, dpi=DPI)
    plt.close(fig)


def plot_combined(all_counts: np.ndarray, one_counts: np.ndarray,
                  n_all: int, n_1t: int, svg: Path, png: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(18.0, 8.0), dpi=DPI,
                             sharex=True, sharey=True)
    im0 = draw_heat(axes[0], all_counts, f"Все удары: N = {n_all}")
    im1 = draw_heat(axes[1], one_counts, f"1T-удары: N = {n_1t}")
    cb0 = fig.colorbar(im0, ax=axes[0], pad=0.015)
    cb0.set_label("количество ударов", fontsize=10)
    cb1 = fig.colorbar(im1, ax=axes[1], pad=0.015)
    cb1.set_label("количество ударов", fontsize=10)
    axes[1].set_ylabel("")
    fig.suptitle(
        "Фаза–частота: все удары и 1T-удары "
        "(Δt/T ≈ 1, |ratio−1| ≤ 0.10; фаза 0 в центре)",
        fontsize=15, y=0.98,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(svg)
    fig.savefig(png, dpi=DPI)
    plt.close(fig)


def main() -> None:
    CAD.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    PIC.mkdir(parents=True, exist_ok=True)

    rows = read_points()
    rows, intervals = add_1t_flags(rows)
    f_bins, phase_bins = heat_bins()
    rows = assign_bins(rows, f_bins, phase_bins)
    all_counts, one_counts = counts_matrices(rows)

    n_all = int(sum(1 for r in rows if r["in_range"]))
    n_1t = int(sum(1 for r in rows if r["in_range"] and r["is_1t"]))
    n_1t_all = int(sum(1 for r in rows if r["is_1t"]))
    n_1t_intervals = int(sum(1 for r in intervals if r["is_1t"]))
    all_1t_keys = {(r["video"], r["impact_id"]) for r in rows if r["is_1t"]}
    all_in_keys = {(r["video"], r["impact_id"]) for r in rows if r["in_range"]}
    in_1t_keys = {(r["video"], r["impact_id"])
                  for r in rows if r["in_range"] and r["is_1t"]}

    ratios_1t = np.array([r["ratio"] for r in intervals if r["is_1t"]], float)
    ratios_all = np.array([r["ratio"] for r in intervals], float)

    assert len(rows) == 1155
    assert int(all_counts.sum()) == n_all
    assert int(one_counts.sum()) == n_1t
    assert in_1t_keys <= all_in_keys
    assert in_1t_keys <= all_1t_keys
    assert n_1t_intervals > 0
    assert np.all(np.isfinite(ratios_1t))
    assert len(f_bins) == 16
    assert all(abs((b["f_hi"] - b["f_lo"]) - F_BIN_WIDTH) < 1e-12
               for b in f_bins)
    assert len(phase_bins) == 24
    assert all(abs((b["phase_signed_hi"] - b["phase_signed_lo"])
                   - PHASE_BIN_DEG) < 1e-12 for b in phase_bins)
    assert phase_bins[0]["phase_signed_lo"] == PHASE_SIGNED_MIN
    assert phase_bins[-1]["phase_signed_hi"] == PHASE_SIGNED_MAX
    for a, b in zip(phase_bins, phase_bins[1:]):
        assert a["phase_signed_hi"] == b["phase_signed_lo"]
    # 0 — граница между бинами -15…0 и 0…15, ровно в центре.
    assert any(b["phase_signed_lo"] == 0.0 for b in phase_bins)
    assert any(b["phase_signed_hi"] == 0.0 for b in phase_bins)
    assert f_bins[0]["f_lo"] == F_MIN and f_bins[-1]["f_hi"] == F_MAX
    for a, b in zip(f_bins, f_bins[1:]):
        assert a["f_hi"] == b["f_lo"]

    # Каждая точка ровно в одной ячейке.
    rebuild_all = np.zeros_like(all_counts)
    rebuild_one = np.zeros_like(one_counts)
    for r in rows:
        if not r["in_range"]:
            continue
        i, j = int(r["heat_f_bin"]) - 1, int(r["phase_bin"]) - 1
        rebuild_all[j, i] += 1
        if r["is_1t"]:
            rebuild_one[j, i] += 1
    assert np.array_equal(rebuild_all, all_counts)
    assert np.array_equal(rebuild_one, one_counts)
    assert np.all((np.array([r["phase_signed"] for r in rows]) >= -180.0)
                  & (np.array([r["phase_signed"] for r in rows]) < 180.0))

    # По видео.
    by_video: dict[str, dict] = {}
    for video in sorted({r["video"] for r in rows}, key=lambda v: int(v[5:])):
        vr = [r for r in rows if r["video"] == video]
        vi = [r for r in vr if r["in_range"]]
        by_video[video] = dict(
            points=len(vr),
            in_range=len(vi),
            one_t_all=sum(1 for r in vr if r["is_1t"]),
            one_t_in_range=sum(1 for r in vi if r["is_1t"]),
            one_t_intervals=sum(1 for r in intervals
                                if r["video"] == video and r["is_1t"]),
        )

    write_heatmap_csv(CAD / "heatmap_phase_freq.csv",
                      f_bins, phase_bins, all_counts, one_counts)
    write_points_csv(CAD / "heatmap_phase_freq_points.csv", rows)
    write_intervals_csv(CAD / "heatmap_phase_freq_intervals.csv", intervals)

    summary = {
        "source": "cad/phase_hist_by_freq_points.csv",
        "method": {
            "one_t": (
                "для каждого видео удары сортируются по t_video; для соседних "
                "i,i+1: dt=t[i+1]-t[i], T_avg=(16/f[i]+16/f[i+1])/2, "
                "ratio=dt/T_avg; 1T если |ratio-1| <= 0.10; удар 1T, если "
                "входит хотя бы в один 1T-интервал"
            ),
            "one_t_tol": ONE_T_TOL,
            "heat_f_range_hz": [F_MIN, F_MAX],
            "heat_f_bin_width_hz": F_BIN_WIDTH,
            "heat_n_f_bins": N_F_BINS,
            "phase_signed_definition": "phase_signed = ((phi + 180) mod 360) - 180",
            "phase_signed_range_deg": [PHASE_SIGNED_MIN, PHASE_SIGNED_MAX],
            "phase_signed_bin_width_deg": PHASE_BIN_DEG,
            "heat_n_phase_bins": N_PHASE_BINS,
            "phase_zero_at_center": True,
            "colormap": "viridis, masked zero cells white",
            "approximation": "none",
        },
        "bins": {
            "f_edges_hz": [F_MIN + i * F_BIN_WIDTH for i in range(N_F_BINS + 1)],
            "phase_signed_edges_deg": [
                PHASE_SIGNED_MIN + j * PHASE_BIN_DEG
                for j in range(N_PHASE_BINS + 1)
            ],
            "last_f_bin_includes_11": True,
            "phase_zero_is_boundary_between_bins": [12, 13],
        },
        "totals": {
            "points_total": len(rows),
            "n_all": n_all,
            "n_1t": n_1t,
            "n_1t_all_f": n_1t_all,
            "n_1t_out_of_range": n_1t_all - n_1t,
            "n_intervals_total": len(intervals),
            "n_1t_intervals": n_1t_intervals,
            "ratio_1t_min": float(np.min(ratios_1t)),
            "ratio_1t_max": float(np.max(ratios_1t)),
            "ratio_all_min": float(np.min(ratios_all)),
            "ratio_all_max": float(np.max(ratios_all)),
            "sum_counts_all": int(all_counts.sum()),
            "sum_counts_1t": int(one_counts.sum()),
        },
        "by_video": by_video,
        "checks": {
            "n_all_equals_in_range": n_all == 1047,
            "n_1t_equals_flagged_in_range": n_1t == len(in_1t_keys),
            "sum_counts_all_equals_n_all": int(all_counts.sum()) == n_all,
            "sum_counts_1t_equals_n_1t": int(one_counts.sum()) == n_1t,
            "one_t_subset_of_all": in_1t_keys <= all_in_keys,
            "one_t_subset_by_video_id": in_1t_keys <= all_1t_keys,
            "f_bins_16_width_0_25": True,
            "phase_bins_24_width_15": True,
            "phase_bins_symmetric_minus180_180": True,
            "phase_zero_at_center": True,
            "every_point_one_cell": True,
        },
    }
    (CAD / "heatmap_phase_freq_summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )

    plot_single(all_counts, f"Все удары: N = {n_all}",
                FIG / "heatmap_phase_freq_all.svg",
                PIC / "heatmap_phase_freq_all.png")
    plot_single(one_counts, f"1T-удары: N = {n_1t}",
                FIG / "heatmap_phase_freq_1t.svg",
                PIC / "heatmap_phase_freq_1t.png")
    plot_combined(all_counts, one_counts, n_all, n_1t,
                  FIG / "heatmap_phase_freq_all_vs_1t.svg",
                  PIC / "heatmap_phase_freq_all_vs_1t.png")

    for path in [CAD / "heatmap_phase_freq.csv",
                 CAD / "heatmap_phase_freq_points.csv",
                 CAD / "heatmap_phase_freq_intervals.csv",
                 CAD / "heatmap_phase_freq_summary.json",
                 FIG / "heatmap_phase_freq_all.svg",
                 FIG / "heatmap_phase_freq_1t.svg",
                 FIG / "heatmap_phase_freq_all_vs_1t.svg",
                 PIC / "heatmap_phase_freq_all.png",
                 PIC / "heatmap_phase_freq_1t.png",
                 PIC / "heatmap_phase_freq_all_vs_1t.png"]:
        assert path.exists() and path.stat().st_size > 0, f"нет файла {path}"
        print(f"{path.relative_to(STAGE)}: {path.stat().st_size} байт")

    print(f"точек всего: {len(rows)}; N_all (7…11 Гц): {n_all}; "
          f"N_1t (7…11 Гц): {n_1t}")
    print(f"1T-интервалов: {n_1t_intervals}; всего интервалов: {len(intervals)}")
    print(f"1T-ударов всего: {n_1t_all}; вне 7…11: {n_1t_all - n_1t}")
    print(f"ratio 1T: {np.min(ratios_1t):.6f}…{np.max(ratios_1t):.6f}")
    print(f"ratio все: {np.min(ratios_all):.6f}…{np.max(ratios_all):.6f}")
    print(f"phase_signed: {PHASE_SIGNED_MIN:.0f}…{PHASE_SIGNED_MAX:.0f}, "
          f"0 в центре; бинов {N_PHASE_BINS} по {PHASE_BIN_DEG:.0f}°")
    print(f"counts all: {int(all_counts.sum())}; counts 1T: {int(one_counts.sum())}")


if __name__ == "__main__":
    main()
