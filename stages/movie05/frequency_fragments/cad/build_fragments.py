#!/usr/bin/env python3
"""Разбиение видео movie04 на квазистационарные по частоте стола фрагменты.

Только чтение stages/movie04:
  video*/cad/table.csv     — кромка стола (t_video, y)
  video*/cad/impacts.csv   — времена всех ударов
  video*/cad/measurements.csv — сверка phase_deg
  video*/cad/summary.json  — сверка периода

Выход — только внутри stages/movie05/frequency_fragments/.

Метод:
  1. z = -(y - mean(y)), переходы z снизу вверх.
  2. Для каждого периода f = 16/T (реальная частота, Гц).
  3. Один относительный порог delta_rel на все видео; он выбирается
     по шуму частоты от цикла к циклу.
  4. Максимально длинные окна с max(f)-min(f) <= delta_rel*f0.
  5. Слияние соседних окон, если это не нарушает порог.
  6. Фрагмент >= 20 с видео; удары не фильтруются по e/профилю шарика.
  7. Фаза удара — по охватывающим переходам; медиана круговая.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
MOVIE05 = STAGE.parent
MOVIE04 = MOVIE05.parent / "movie04"

K = 16.0
MIN_DURATION_S = 20.0
MIN_IMPACTS_MAIN = 10
MIN_IMPACTS_LOW = 5
PERIOD_MIN_S = 1.0
PERIOD_MAX_S = 3.0
GAP_S = 0.25
BLOCK_TARGET_S = 10.0
DELTA_REL = 0.05
DELTA_CANDIDATES = (0.02, 0.03, 0.04, 0.05, 0.06, 0.07)
VIDEOS = tuple(f"video{i}" for i in range(1, 14) if i != 6)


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


def read_table(video: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rows = read_csv(MOVIE04 / video / "cad" / "table.csv")
    t = np.array([num(r.get("t")) for r in rows], float)
    y = np.array([num(r.get("y")) for r in rows], float)
    valid = np.array([int(num(r.get("valid"))) for r in rows], int)
    interp = np.array([int(num(r.get("interpolated"))) for r in rows], int)
    keep = np.isfinite(t) & np.isfinite(y)
    return t[keep], y[keep], valid[keep], interp[keep]


def continuous_blocks(t: np.ndarray, max_gap: float = GAP_S) -> list[tuple[int, int]]:
    if len(t) < 3:
        return []
    gaps = np.diff(t)
    med = float(np.median(gaps)) if len(gaps) else 0.033
    lim = max(max_gap, 8.0 * med)
    cuts = np.where(gaps > lim)[0] + 1
    starts = np.r_[0, cuts]
    ends = np.r_[cuts, len(t)]
    return [(int(a), int(b)) for a, b in zip(starts, ends) if b - a >= 5]


def crossings_for_block(t: np.ndarray, y: np.ndarray, y0: float) -> list[float]:
    z = -(y - y0)
    out = []
    for i in range(len(z) - 1):
        a, b = z[i], z[i + 1]
        if a < 0.0 <= b and b != a:
            frac = -a / (b - a)
            out.append(float(t[i] + frac * (t[i + 1] - t[i])))
    return out


def build_cycles(t: np.ndarray, y: np.ndarray, interp: np.ndarray) -> tuple[list[dict], list[dict]]:
    """Возвращает циклы и блоки; цикл — между двумя переходами вверх."""
    finite = np.isfinite(t) & np.isfinite(y)
    t = t[finite]
    y = y[finite]
    interp = interp[finite]
    y0 = float(np.mean(y))
    blocks = continuous_blocks(t)
    cycles = []
    block_info = []
    run = -1
    for bi, (a, b) in enumerate(blocks):
        cs = crossings_for_block(t[a:b], y[a:b], y0)
        run += 1
        accepted = 0
        for k in range(len(cs) - 1):
            t0, t1 = cs[k], cs[k + 1]
            T = t1 - t0
            if not (PERIOD_MIN_S <= T <= PERIOD_MAX_S):
                # Плохой период: не соединяем циклы через него.
                run += 1
                continue
            cycles.append(dict(
                run=run,
                t0=t0,
                t1=t1,
                T=T,
                f=1.0 / T,
                mid=0.5 * (t0 + t1),
                n_interp=int(np.sum(interp[(t >= t0) & (t < t1)])),
                n_frames=int(np.sum((t >= t0) & (t < t1))),
            ))
            accepted += 1
        block_info.append(dict(
            block=bi, t0=float(t[a]), t1=float(t[b - 1]), n_crossings=len(cs),
            n_cycles=accepted, run_start=run,
        ))
    cycles.sort(key=lambda c: c["t0"])
    return cycles, block_info


def cycles_by_run(cycles: list[dict]) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {}
    for c in cycles:
        out.setdefault(int(c["run"]), []).append(c)
    for rs in out.values():
        rs.sort(key=lambda c: c["t0"])
    return out


def noise_rel(cycles: list[dict], f0: float) -> float:
    diffs = []
    for rs in cycles_by_run(cycles).values():
        f = np.array([c["f"] for c in rs], float)
        if len(f) >= 3:
            diffs.extend(np.diff(f).tolist())
    if not diffs or not np.isfinite(f0) or f0 <= 0:
        return float("nan")
    d = np.asarray(diffs, float)
    mad = float(np.median(np.abs(d - np.median(d))))
    sigma = 1.4826 * mad / math.sqrt(2.0)
    return sigma / f0


def block_noise_rel(cycles: list[dict], f0: float) -> float:
    """Диагностика: разброс частот соседних 10-секундных блоков."""
    diffs = []
    for rs in cycles_by_run(cycles).values():
        fb = np.array([b["f"] for b in make_blocks(rs)], float)
        if len(fb) >= 3:
            diffs.extend(np.diff(fb).tolist())
    if not diffs or not np.isfinite(f0) or f0 <= 0:
        return float("nan")
    d = np.asarray(diffs, float)
    mad = float(np.median(np.abs(d - np.median(d))))
    return 1.4826 * mad / math.sqrt(2.0) / f0


def make_blocks(rs: list[dict], target: float = BLOCK_TARGET_S) -> list[dict]:
    """Блоки примерно по target секунд, границы — на переходах вверх."""
    out = []
    i = 0
    n = len(rs)
    while i < n:
        j = i
        while j + 1 < n and (rs[j]["t1"] - rs[i]["t0"]) < target:
            j += 1
        out.append(dict(i=i, j=j,
                        f=float(np.median([c["f"] for c in rs[i:j + 1]])),
                        t0=float(rs[i]["t0"]), t1=float(rs[j]["t1"])))
        i = j + 1
    return out


def block_segments(rs: list[dict], dabs: float) -> tuple[list[dict], list[dict]]:
    """Сегменты из блоков: сначала максимально длинные, затем слияние."""
    blocks = make_blocks(rs)
    if not blocks:
        return [], blocks
    fb = np.array([b["f"] for b in blocks], float)
    segs = []
    i = 0
    n = len(blocks)
    while i < n:
        j = i + 1
        while j < n and (float(np.max(fb[i:j + 1]) - np.min(fb[i:j + 1])) <= dabs):
            j += 1
        segs.append(dict(i=i, j=j - 1))
        i = j
    # слияние соседних сегментов, если объединённый размах всё ещё в допуске
    changed = True
    while changed and len(segs) > 1:
        changed = False
        out = [segs[0]]
        for s in segs[1:]:
            prev = out[-1]
            if float(np.max(fb[prev["i"]:s["j"] + 1])
                     - np.min(fb[prev["i"]:s["j"] + 1])) <= dabs + 1e-12:
                prev["j"] = s["j"]
                changed = True
            else:
                out.append(s)
        segs = out
    for s in segs:
        s["ci"] = blocks[s["i"]]["i"]
        s["cj"] = blocks[s["j"]]["j"]
        s["t0"] = float(rs[s["ci"]]["t0"])
        s["t1"] = float(rs[s["cj"]]["t1"])
        s["duration"] = s["t1"] - s["t0"]
        s["block_f"] = [float(x) for x in fb[s["i"]:s["j"] + 1]]
    return segs, blocks


def segment_all(cycles: list[dict], delta_rel: float, f0: float) -> list[dict]:
    dabs = delta_rel * f0 if np.isfinite(f0) and f0 > 0 else 0.02
    out = []
    for run, rs in sorted(cycles_by_run(cycles).items()):
        segs, blocks = block_segments(rs, dabs)
        for s in segs:
            out.append(dict(run=run, i=s["ci"], j=s["cj"],
                            t0=s["t0"], t1=s["t1"],
                            duration=s["duration"], rs=rs,
                            block_f=s["block_f"], dabs=dabs))
    out.sort(key=lambda s: s["t0"])
    return out


def circular_median_deg(angles: np.ndarray) -> float:
    """Точная круговая медиана (минимум суммы угловых расстояний)."""
    a = np.mod(np.asarray(angles, float), 360.0)
    if len(a) == 0:
        return float("nan")
    if len(a) == 1:
        return float(a[0])
    s = np.sort(a)
    mids = 0.5 * (s + np.roll(s, -1))
    mids = np.mod(mids + np.where(np.roll(s, -1) < s, 180.0, 0.0), 360.0)
    cand = np.r_[s, mids]
    best, best_val = float(cand[0]), float("inf")
    for c in cand:
        d = np.abs((a - c + 180.0) % 360.0 - 180.0)
        val = float(np.sum(d))
        if val < best_val - 1e-12:
            best_val, best = val, float(c)
    return best % 360.0


def circular_stats(angles: np.ndarray) -> dict:
    a = np.radians(np.mod(np.asarray(angles, float), 360.0))
    if len(a) == 0:
        return dict(mean=float("nan"), R=float("nan"), std=float("nan"))
    s, c = np.sin(a), np.cos(a)
    mean = math.degrees(math.atan2(float(np.mean(s)), float(np.mean(c)))) % 360.0
    R = float(math.hypot(float(np.mean(c)), float(np.mean(s))))
    std = math.degrees(math.sqrt(max(0.0, -2.0 * math.log(max(R, 1e-12)))))
    return dict(mean=mean, R=R, std=std)


def wrapped_diff(a: float, b: float) -> float:
    return float((a - b + 180.0) % 360.0 - 180.0)


def main() -> None:
    outdir = STAGE / "cad"
    outdir.mkdir(parents=True, exist_ok=True)

    tables = {}
    impacts = {}
    measurements = {}
    summaries = {}
    skipped = []

    for v in VIDEOS:
        base = MOVIE04 / v / "cad"
        try:
            t, y, valid, interp = read_table(v)
            cycles, blocks = build_cycles(t, hampel(y, 2), interp)
            if len(cycles) < 5:
                skipped.append(dict(video=v, reason="too few cycles"))
                continue
            f0 = float(np.median([c["f"] for c in cycles]))
            if not np.isfinite(f0) or f0 <= 0:
                skipped.append(dict(video=v, reason="bad f0"))
                continue
            tables[v] = dict(cycles=cycles, blocks=blocks, f0=f0,
                             n_frames=len(t))
            impacts[v] = read_csv(base / "impacts.csv")
            measurements[v] = read_csv(base / "measurements.csv")
            summaries[v] = json.loads((base / "summary.json").read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            skipped.append(dict(video=v, reason=f"{type(exc).__name__}: {exc}"))
            print(f"{v}: пропущено — {type(exc).__name__}: {exc}", file=sys.stderr)

    if not tables:
        print("нет ни одного видео с валидными циклами", file=sys.stderr)
        sys.exit(2)

    # Один относительный порог на все видео.
    noises = []
    block_noises = []
    for v, d in tables.items():
        rel = noise_rel(d["cycles"], d["f0"])
        brel = block_noise_rel(d["cycles"], d["f0"])
        d["noise_rel"] = rel
        d["block_noise_rel"] = brel
        if np.isfinite(rel):
            noises.append(rel)
        if np.isfinite(brel):
            block_noises.append(brel)
    delta_rel = DELTA_REL
    print(f"шум цикла: медиана={np.median(noises):.4%}; "
          f"шум 10-с блоков: медиана={np.median(block_noises):.4%}; "
          f"принят delta_rel={delta_rel:.2%} для всех видео")

    sensitivity = []
    for cand in DELTA_CANDIDATES:
        cnt = 0
        main = 0
        low = 0
        durations = []
        spreads = []
        for v, d in tables.items():
            segs = segment_all(d["cycles"], cand, d["f0"])
            for s in segs:
                if s["duration"] < MIN_DURATION_S:
                    continue
                cnt += 1
                durations.append(s["duration"])
                fb = np.array(s["block_f"], float)
                spreads.append((np.max(fb) - np.min(fb))
                               / max(float(np.median(fb)), 1e-12))
                n_imp = sum(1 for r in impacts[v]
                            if s["t0"] <= num(r.get("t_video")) < s["t1"])
                if n_imp >= MIN_IMPACTS_MAIN:
                    main += 1
                elif n_imp >= MIN_IMPACTS_LOW:
                    low += 1
        sensitivity.append(dict(
            delta_rel=cand, n_fragments=cnt, n_main=main, n_low=low,
            median_duration=float(np.median(durations)) if durations else None,
            median_rel_spread=float(np.median(spreads)) if spreads else None,
        ))
        print(f"  delta={cand:.1%}: фрагментов {cnt}, main {main}, low {low}, "
              f"мед. длит. {np.median(durations) if durations else float('nan'):.1f} с, "
              f"мед. разброс блоков {np.median(spreads) if spreads else float('nan'):.2%}")

    fragments = []
    fragment_impacts = []
    phase_checks = []

    for v, d in tables.items():
        cycles = d["cycles"]
        segs = segment_all(cycles, delta_rel, d["f0"])
        imp_rows = impacts[v]

        # измерения movie04 для сверки фазы
        meas = {}
        for r in measurements[v]:
            if r.get("row_type") != "impact":
                continue
            tv = num(r.get("t_video"))
            ph = num(r.get("phase_deg"))
            if np.isfinite(tv) and np.isfinite(ph):
                meas[str(r.get("impact_id", ""))] = (tv, ph)

        for idx, s in enumerate(segs, start=1):
            t0, t1 = s["t0"], s["t1"]
            rs = s["rs"][s["i"]:s["j"] + 1]
            f = np.array([c["f"] for c in rs], float)
            fb = np.array(s["block_f"], float)
            inside = [r for r in imp_rows
                      if t0 <= num(r.get("t_video")) < t1]
            phases = []
            for r in inside:
                tv = num(r.get("t_video"))
                cyc = next((c for c in rs if c["t0"] <= tv < c["t1"]), None)
                if cyc is None:
                    continue
                ph = (360.0 * (tv - cyc["t0"]) / cyc["T"]) % 360.0
                phases.append(ph)
                # сверка с measurements.csv по id удара
                key = str(r.get("id", ""))
                if key in meas:
                    mt, mp = meas[key]
                    if abs(mt - tv) <= 0.05:
                        phase_checks.append(dict(
                            video=v, impact_id=key,
                            t_video=tv, phase_recalc=ph,
                            phase_stored=mp, diff=wrapped_diff(ph, mp),
                        ))
                fragment_impacts.append(dict(
                    video=v, fragment=idx, impact_id=r.get("id", ""),
                    t_video=f"{tv:.5f}", phase_deg=f"{ph:.4f}",
                    e=r.get("e", ""),
                ))
            n_phase = len(phases)
            if n_phase:
                ph_arr = np.array(phases, float)
                med = circular_median_deg(ph_arr)
                st = circular_stats(ph_arr)
                rel = np.abs((ph_arr - med + 180.0) % 360.0 - 180.0)
                p16 = float((med - np.percentile(rel, 16)) % 360.0)
                p84 = float((med + np.percentile(rel, 84)) % 360.0)
                pmin = float((med - np.max(rel)) % 360.0)
                pmax = float((med + np.max(rel)) % 360.0)
            else:
                med = st = p16 = p84 = pmin = pmax = float("nan")
                st = dict(mean=float("nan"), R=float("nan"), std=float("nan"))
            dur = t1 - t0
            spread = (float(np.max(fb) - np.min(fb))
                      / max(float(np.median(fb)), 1e-12))
            stable = bool(dur >= MIN_DURATION_S
                          and (float(np.max(fb) - np.min(fb))) <= s["dabs"] + 1e-9)
            if dur < MIN_DURATION_S:
                plot_class = "excluded_short"
            elif n_phase < MIN_IMPACTS_LOW:
                plot_class = "excluded_few"
            elif n_phase < MIN_IMPACTS_MAIN:
                plot_class = "low_n"
            else:
                plot_class = "main"
            note = []
            if not stable:
                note.append(f"block_spread>{delta_rel:.2%}")
            if n_phase < MIN_IMPACTS_MAIN:
                note.append(f"n_phase<{MIN_IMPACTS_MAIN}")
            fragments.append(dict(
                video=v, fragment=idx,
                t0_video=f"{t0:.5f}", t1_video=f"{t1:.5f}",
                duration_s=f"{dur:.4f}", n_cycles=len(rs),
                n_blocks=len(fb),
                f_video_med=f"{np.median(f):.8f}",
                f_video_min=f"{np.min(f):.8f}",
                f_video_max=f"{np.max(f):.8f}",
                f_video_p10=f"{np.percentile(f, 10):.8f}",
                f_video_p90=f"{np.percentile(f, 90):.8f}",
                f_trend_med=f"{np.median(fb):.8f}",
                f_trend_min=f"{np.min(fb):.8f}",
                f_trend_max=f"{np.max(fb):.8f}",
                f_real_med=f"{np.median(f)*K:.6f}",
                f_real_min=f"{np.min(f)*K:.6f}",
                f_real_max=f"{np.max(f)*K:.6f}",
                f_real_trend_min=f"{np.min(fb)*K:.6f}",
                f_real_trend_max=f"{np.max(fb)*K:.6f}",
                f_rel_spread=f"{spread:.8f}",
                stable=int(stable),
                n_impacts=len(inside), n_phase=n_phase,
                phase_median_deg=f"{med:.4f}" if np.isfinite(med) else "",
                phase_circ_mean_deg=f"{st['mean']:.4f}" if np.isfinite(st['mean']) else "",
                phase_r=f"{st['R']:.6f}" if np.isfinite(st['R']) else "",
                phase_circ_std_deg=f"{st['std']:.4f}" if np.isfinite(st['std']) else "",
                phase_p16_deg=f"{p16:.4f}" if np.isfinite(p16) else "",
                phase_p84_deg=f"{p84:.4f}" if np.isfinite(p84) else "",
                phase_min_deg=f"{pmin:.4f}" if np.isfinite(pmin) else "",
                phase_max_deg=f"{pmax:.4f}" if np.isfinite(pmax) else "",
                plot_class=plot_class,
                note=";".join(note),
            ))

        # сохранение всех фрагментов, включая слишком короткие/без ударов
        print(f"{v}: циклов {len(cycles)}, f0={d['f0']*K:.3f} Гц, "
              f"фрагментов {len(segs)}, ударов {len(imp_rows)}")

    # запись
    ffields = list(fragments[0].keys()) if fragments else []
    with open(outdir / "fragments.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ffields)
        w.writeheader()
        w.writerows(fragments)
    if fragment_impacts:
        with open(outdir / "fragment_impacts.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(fragment_impacts[0].keys()))
            w.writeheader()
            w.writerows(fragment_impacts)

    # сводка
    by_video = {}
    for v in VIDEOS:
        fr = [f for f in fragments if f["video"] == v]
        by_video[v] = dict(
            n_fragments=len(fr),
            n_main=sum(f["plot_class"] == "main" for f in fr),
            n_low=sum(f["plot_class"] == "low_n" for f in fr),
            n_excluded=sum(f["plot_class"].startswith("excluded") for f in fr),
            duration_total=round(sum(float(f["duration_s"]) for f in fr), 3),
            impacts_total=sum(int(f["n_impacts"]) for f in fr),
        )
    diffs = [abs(c["diff"]) for c in phase_checks if np.isfinite(c["diff"])]
    wrap_bug = [c for c in phase_checks
                if np.isfinite(c["diff"]) and abs(c["diff"]) > 5.0
                and (c["phase_recalc"] < 10.0 or c["phase_recalc"] > 350.0)]
    clean_diffs = [abs(c["diff"]) for c in phase_checks
                   if np.isfinite(c["diff"])
                   and not (abs(c["diff"]) > 5.0
                            and (c["phase_recalc"] < 10.0
                                 or c["phase_recalc"] > 350.0))]
    if phase_checks:
        with open(outdir / "phase_check.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(phase_checks[0].keys()))
            w.writeheader()
            w.writerows(phase_checks)
    summary = dict(
        method=dict(
            source="stages/movie04 video*/cad/{table,impacts,measurements,summary}",
            phase_zero="переход стола снизу вверх через среднее",
            frequency="f_real = 16/T, T по переходам вверх",
            min_duration_s=MIN_DURATION_S,
            min_impacts_main=MIN_IMPACTS_MAIN,
            min_impacts_low=MIN_IMPACTS_LOW,
            period_range_s=[PERIOD_MIN_S, PERIOD_MAX_S],
            gap_s=GAP_S,
            block_target_s=BLOCK_TARGET_S,
            delta_rel=delta_rel,
            delta_rule="единый 5% на все видео: порог смены режима частоты между 10-с блоками",
            videos=list(tables.keys()),
            excluded_videos={"video6": "исключён: нет свободного полёта",
                             **{v["video"]: v["reason"] for v in skipped}},
        ),
        noise=dict(
            per_video={v: d.get("noise_rel") for v, d in tables.items()},
            block_per_video={v: d.get("block_noise_rel") for v, d in tables.items()},
            median=float(np.median(noises)) if noises else None,
            block_median=float(np.median(block_noises)) if block_noises else None,
            block_p95=float(np.percentile(block_noises, 95)) if block_noises else None,
        ),
        sensitivity=sensitivity,
        by_video=by_video,
        totals=dict(
            n_fragments=len(fragments),
            n_main=sum(f["plot_class"] == "main" for f in fragments),
            n_low=sum(f["plot_class"] == "low_n" for f in fragments),
            n_excluded=sum(f["plot_class"].startswith("excluded") for f in fragments),
            n_phase_checks=len(diffs),
            n_phase_check_wrap_bug=len(wrap_bug),
            phase_check_median_abs_deg=float(np.median(clean_diffs)) if clean_diffs else None,
            phase_check_max_abs_deg=float(np.max(clean_diffs)) if clean_diffs else None,
            phase_check_max_abs_deg_including_wrap=float(np.max(diffs)) if diffs else None,
        ),
    )
    (outdir / "summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    print("итого:", summary["totals"])
    if clean_diffs:
        print(f"сверка фазы: n={len(clean_diffs)}, медиана |Δ|={np.median(clean_diffs):.4f}°, "
              f"max={np.max(clean_diffs):.4f}°; wrap-баг movie04: {len(wrap_bug)} ударов")


if __name__ == "__main__":
    main()
