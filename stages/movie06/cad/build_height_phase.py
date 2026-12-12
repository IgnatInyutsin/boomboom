#!/usr/bin/env python3
"""Высотная фаза удара, QC амплитуды и единый all_points.csv.

Источники (только чтение):
  stages/movie04/videoN/cad/{measurements,impacts,table}.csv, summary.json
  stages/movie02/cad/{measurements,impacts}.csv, summary.json
  stages/movie02_exp/cad/series_impacts.csv

Выход (только stages/movie06):
  cad/all_points.csv   — единый мастер-файл, одна строка на удар
  cad/summary.json     — счётчики, Hampel, QC, проверки
"""
from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import savgol_filter

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
STAGES = STAGE.parent
MOVIE04 = STAGES / "movie04"
MOVIE02 = STAGES / "movie02"
MOVIE02_EXP = STAGES / "movie02_exp"

K = 16.0
HAMPEL_K = 2
HAMPEL_NSIGMA = 3.0
AMP_HAMPEL_K = 3
AMP_HAMPEL_NSIGMA = 3.0
PERIOD_MIN_S = 1.0
PERIOD_MAX_S = 3.0
GAP_S = 0.25
MIN_CYCLE_FRAMES = 10
MIN_VALID_FRAC = 0.50
MAX_INTERP_FRAC = 0.25
ONE_T_TOL = 0.10
AMP_ABS_MIN = 0.2
AMP_ABS_MAX = 50.0
AMP_ORDER_RATIO = 10.0
AMP_HAMPEL_EXCL_RATIO = 5.0
S_CLAMP = 1.10

FIELDS = [
    "point_id", "source", "video", "video_num", "impact_id", "series_id",
    "t_video", "t_real",
    "z_table_mm", "trend_mm", "z_detr_mm", "h_mm",
    "cycle_id", "cycle_t0", "cycle_t1", "T_video_s", "f_real_hz", "f_source",
    "cycle_n_frames", "cycle_valid_frac", "cycle_interp_frac", "cycle_offset_mm",
    "A_mm", "A_fit_mm", "A_med_video_mm", "A_expected_mm",
    "A_expected_raw_mm", "A_expected_source",
    "A_ratio_median", "A_ratio_expected", "A_ratio_fit",
    "amp_hampel_flag", "amp_hampel_zscore",
    "s_raw", "s_used", "cos_phi", "phase_deg", "phase_time_deg", "dphase_deg",
    "v_table_mm_s", "v_used_mm_s", "v_sign", "cos_source",
    "h_over_A_flag", "clamp_flag", "amp_flag",
    "dt_left", "T_left", "ratio_left", "is_1t_left",
    "dt_right", "T_right", "ratio_right", "is_1t_right",
    "one_t_strict_raw", "one_t_strict_main", "one_t_any_raw",
    "one_t_published", "one_t_main",
    "e", "criterion",
    "used_main", "exclude_reason", "qc_flags",
]


def num(value) -> float:
    if value is None:
        return float("nan")
    text = str(value).strip()
    if text in ("", "nan", "NaN", "None", "null"):
        return float("nan")
    try:
        return float(text)
    except ValueError:
        return float("nan")


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def fmt(value, ndigits: int = 6) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    try:
        v = float(value)
    except (TypeError, ValueError):
        return str(value)
    if not math.isfinite(v):
        return ""
    return f"{v:.{ndigits}f}"


def hampel(values: np.ndarray, k: int = HAMPEL_K,
           nsigma: float = HAMPEL_NSIGMA) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Hampel с порогом; NaN-aware. Возвращает cleaned, mask, sigma."""
    x = np.asarray(values, float)
    n = len(x)
    med = np.full(n, np.nan, float)
    mad = np.full(n, np.nan, float)
    for i in range(n):
        a = max(0, i - k)
        b = min(n, i + k + 1)
        w = x[a:b]
        w = w[np.isfinite(w)]
        if len(w) >= 3:
            m = float(np.median(w))
            med[i] = m
            mad[i] = float(np.median(np.abs(w - m)))
        else:
            med[i] = x[i]
            mad[i] = 0.0
    sigma = 1.4826 * mad
    mask = (np.isfinite(x) & np.isfinite(med) & np.isfinite(sigma)
            & (sigma > 1e-12) & (np.abs(x - med) > nsigma * sigma))
    cleaned = x.copy()
    cleaned[mask] = med[mask]
    return cleaned, mask, sigma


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


def crossings(z: np.ndarray, t: np.ndarray) -> list[float]:
    out: list[float] = []
    for i in range(1, len(z)):
        a, b = z[i - 1], z[i]
        if math.isfinite(a) and math.isfinite(b) and a < 0.0 <= b and b != a:
            frac = -a / (b - a)
            out.append(float(t[i - 1] + frac * (t[i] - t[i - 1])))
    return out


def fit_cycle_amplitude(t: np.ndarray, z: np.ndarray, t0: float,
                        t1: float) -> tuple[float, float, float]:
    """Гармонический фит внутри цикла: A_fit, offset, rms."""
    if len(t) < 8 or not (t1 > t0):
        return float("nan"), float("nan"), float("nan")
    u = (t - t0) / (t1 - t0)
    X = np.column_stack([
        np.ones(len(t)),
        np.sin(2.0 * math.pi * u),
        np.cos(2.0 * math.pi * u),
    ])
    coef, *_ = np.linalg.lstsq(X, z, rcond=None)
    model = X @ coef
    rms = float(np.sqrt(np.mean((z - model) ** 2)))
    A = float(math.hypot(coef[1], coef[2]))
    return A, float(coef[0]), rms


def load_movie04(video_num: int) -> dict:
    video = f"video{video_num}"
    base = MOVIE04 / video
    meas_path = base / "cad" / "measurements.csv"
    if not meas_path.exists():
        raise FileNotFoundError(meas_path)
    rows = read_csv(meas_path)
    frames = []
    impacts_meas = {}
    for r in rows:
        rt = (r.get("row_type") or "").strip()
        if rt == "frame":
            t = num(r.get("t_video"))
            z = num(r.get("z_table_mm"))
            if math.isfinite(t) and math.isfinite(z):
                frames.append({
                    "t": t,
                    "z": z,
                    "frame": int(num(r.get("frame"))) if math.isfinite(num(r.get("frame"))) else -1,
                    "valid": 1,
                    "interp": 0,
                })
        elif rt == "impact":
            key = str(r.get("impact_id", "")).strip()
            impacts_meas[key] = r
    # Флаги кромки из table.csv
    table_path = base / "cad" / "table.csv"
    flags = {}
    if table_path.exists():
        for r in read_csv(table_path):
            f = num(r.get("frame"))
            if math.isfinite(f):
                flags[int(f)] = (
                    int(num(r.get("valid"))) if math.isfinite(num(r.get("valid"))) else 1,
                    int(num(r.get("interpolated"))) if math.isfinite(num(r.get("interpolated"))) else 0,
                )
    for fr in frames:
        v, it = flags.get(fr["frame"], (1, 0))
        fr["valid"] = v
        fr["interp"] = it
    frames.sort(key=lambda x: x["t"])
    # Удары
    impact_rows = []
    for r in read_csv(base / "cad" / "impacts.csv"):
        t = num(r.get("t_video"))
        if not math.isfinite(t):
            continue
        impact_rows.append({
            "impact_id": str(r.get("id", "")).strip(),
            "series_id": "",
            "t": t,
            "z_table": num(r.get("z_table")),
            "v_table": num(r.get("v_table")),
            "e": num(r.get("e")),
            "criterion": str(r.get("criterion", "")).strip(),
        })
    impact_rows.sort(key=lambda x: x["t"])
    summary = json.loads((base / "cad" / "summary.json").read_text(encoding="utf-8"))
    return {
        "source": "movie04", "video": video, "video_num": video_num,
        "frames": frames, "impacts": impact_rows,
        "stroke_mm": num(summary.get("table_stroke_mm")),
        "period_s": num(summary.get("table_period_s")),
    }


def load_movie02_exp() -> dict:
    meas_rows = read_csv(MOVIE02 / "cad" / "measurements.csv")
    frames = []
    for r in meas_rows:
        if (r.get("row_type") or "").strip() != "frame":
            continue
        t = num(r.get("t_video"))
        z = num(r.get("z_table_mm"))
        if not (math.isfinite(t) and math.isfinite(z)):
            continue
        interp = 0
        if math.isfinite(num(r.get("table_interp"))) and int(num(r.get("table_interp"))) != 0:
            interp = 1
        if math.isfinite(num(r.get("duplicate"))) and int(num(r.get("duplicate"))) != 0:
            interp = 1
        frames.append({
            "t": t, "z": z,
            "frame": int(num(r.get("frame"))) if math.isfinite(num(r.get("frame"))) else -1,
            "valid": 1, "interp": interp,
        })
    frames.sort(key=lambda x: x["t"])
    # v_table/e по id из movie02/impacts.csv
    phys = {}
    for r in read_csv(MOVIE02 / "cad" / "impacts.csv"):
        key = str(r.get("id", "")).strip()
        phys[key] = (num(r.get("v_table")), num(r.get("e")))
    impact_rows = []
    for r in read_csv(MOVIE02_EXP / "cad" / "series_impacts.csv"):
        key = str(r.get("impact_id", "")).strip()
        t = num(r.get("t_video_s"))
        if not math.isfinite(t):
            continue
        v, e = phys.get(key, (float("nan"), float("nan")))
        impact_rows.append({
            "impact_id": key,
            "series_id": str(r.get("series_id", "")).strip(),
            "t": t,
            "z_table": num(r.get("z_table_mm")),
            "v_table": v,
            "e": e,
            "criterion": "movie02_exp_series",
        })
    impact_rows.sort(key=lambda x: x["t"])
    summary = json.loads((MOVIE02 / "cad" / "summary.json").read_text(encoding="utf-8"))
    stroke = num(summary.get("calibration", {}).get("table_stroke_mm"))
    f_video = num(summary.get("phase", {}).get("f_video_median"))
    period_s = (1.0 / f_video) if math.isfinite(f_video) and f_video > 0 else float("nan")
    return {
        "source": "movie02_exp", "video": "movie02", "video_num": 0,
        "frames": frames, "impacts": impact_rows,
        "stroke_mm": stroke,
        "period_s": period_s,
    }


def build_cycles(ds: dict) -> tuple[list[dict], list[dict], dict]:
    """Hampel, тренд, переходы, циклы."""
    frames = ds["frames"]
    t = np.array([f["t"] for f in frames], float)
    z_raw = np.array([f["z"] for f in frames], float)
    valid = np.array([f["valid"] for f in frames], int)
    interp = np.array([f["interp"] for f in frames], int)

    blocks = continuous_blocks(t)
    block_data = []
    cycles: list[dict] = []
    hampel_frames = 0
    hampel_replaced = 0
    T_hint = ds.get("period_s", float("nan"))
    if not math.isfinite(T_hint) or T_hint <= 0:
        T_hint = float(np.median(np.diff(t))) * 50.0

    for bi, (a, b) in enumerate(blocks):
        tt = t[a:b]
        zz = z_raw[a:b]
        vv = valid[a:b]
        ii = interp[a:b]
        if len(tt) < 20:
            continue
        zc, mask, _ = hampel(zz)
        hampel_frames += len(zz)
        hampel_replaced += int(mask.sum())
        dt_med = float(np.median(np.diff(tt))) if len(tt) > 1 else 0.033
        fps = 1.0 / dt_med if dt_med > 0 else 30.0
        win = int(round(2.2 * T_hint * fps))
        win += (win % 2 == 0)
        win = max(7, min(win, len(zc) - (1 - len(zc) % 2)))
        if win % 2 == 0:
            win -= 1
        if win < 7 or win >= len(zc):
            continue
        trend = savgol_filter(zc, win, 2, mode="interp")
        zd = zc - trend
        cs = crossings(zd, tt)
        block_data.append({
            "t": tt, "z_clean": zc, "trend": trend, "z_detr": zd,
            "valid": vv, "interp": ii, "crossings": cs,
        })
        for k in range(len(cs) - 1):
            t0, t1 = cs[k], cs[k + 1]
            T = t1 - t0
            sel = (tt >= t0) & (tt < t1)
            n = int(sel.sum())
            if n < 3:
                continue
            zs = zd[sel]
            A = float((np.max(zs) - np.min(zs)) / 2.0) if n else float("nan")
            offset = float((np.max(zs) + np.min(zs)) / 2.0) if n else float("nan")
            A_fit, off_fit, rms_fit = fit_cycle_amplitude(tt[sel], zs, t0, t1)
            vfrac = float(np.mean(vv[sel] == 1)) if n else float("nan")
            ifrac = float(np.mean(ii[sel] == 1)) if n else float("nan")
            reasons = []
            if not (PERIOD_MIN_S <= T <= PERIOD_MAX_S):
                reasons.append("bad_period")
            if n < MIN_CYCLE_FRAMES:
                reasons.append("too_few_frames")
            if math.isfinite(vfrac) and vfrac < MIN_VALID_FRAC:
                reasons.append("low_valid_frac")
            if math.isfinite(ifrac) and ifrac > MAX_INTERP_FRAC:
                reasons.append("high_interp_frac")
            if not (math.isfinite(A) and A > 0):
                reasons.append("bad_amplitude")
            if not (math.isfinite(A_fit) and A_fit > 0):
                reasons.append("bad_fit")
            cid = f"{ds['video']}:{bi}:{k}"
            cycles.append({
                "cycle_id": cid,
                "block": bi,
                "t0": float(t0), "t1": float(t1), "T": float(T),
                "n": n, "valid_frac": vfrac, "interp_frac": ifrac,
                "A": A, "offset": offset,
                "A_fit": A_fit, "offset_fit": off_fit, "rms_fit": rms_fit,
                "valid": int(not reasons), "invalid_reason": ";".join(reasons),
            })
    cycles.sort(key=lambda c: c["t0"])
    return cycles, block_data, {
        "frames": hampel_frames,
        "replaced": hampel_replaced,
        "frac": (hampel_replaced / hampel_frames) if hampel_frames else 0.0,
        "blocks": len(blocks),
    }


def assign_points(ds: dict, cycles: list[dict], block_data: list[dict],
                  hampel_stats: dict) -> list[dict]:
    """Строки all_points.csv для одного источника/видео."""
    video = ds["video"]
    impacts = ds["impacts"]
    stroke = ds.get("stroke_mm", float("nan"))
    A_expected_raw = stroke / 2.0 if math.isfinite(stroke) and stroke > 0 else float("nan")
    valid_cycles = [c for c in cycles if c["valid"]]
    A_vals = np.array([c["A"] for c in valid_cycles
                       if math.isfinite(c["A"]) and c["A"] > 0], float)
    A_med = float(np.median(A_vals)) if len(A_vals) else float("nan")
    # Ожидаемая амплитуда из summary используется только если она согласуется
    # с медианой видео в пределах 0.25..4. Иначе summary-ход ненадёжен
    # (например, video2: stroke 92.8 мм при A_med 8.7 мм).
    A_expected = A_expected_raw
    A_expected_source = "stroke"
    if not (math.isfinite(A_expected_raw) and A_expected_raw > 0):
        A_expected = A_med
        A_expected_source = "median_fallback"
    elif math.isfinite(A_med) and A_med > 0:
        if not (0.25 * A_med <= A_expected_raw <= 4.0 * A_med):
            A_expected = A_med
            A_expected_source = "median_fallback"
    if not (math.isfinite(A_expected) and A_expected > 0):
        A_expected = A_med
        A_expected_source = "median_fallback"

    # Hampel на ряд амплитуд (по валидным циклам, в порядке времени)
    amp_flags: dict[str, tuple[int, float]] = {}
    if valid_cycles:
        Aseq = np.array([c["A"] for c in valid_cycles], float)
        _, amask, asigma = hampel(Aseq, k=AMP_HAMPEL_K,
                                  nsigma=AMP_HAMPEL_NSIGMA)
        for c, flag, sig in zip(valid_cycles, amask, asigma):
            med = float(np.median(Aseq)) if len(Aseq) else float("nan")
            z = ((c["A"] - med) / (1.4826 * sig)) if sig > 0 else 0.0
            amp_flags[c["cycle_id"]] = (int(bool(flag)), float(z))
    else:
        Aseq = np.array([], float)

    cycles_by_block: dict[int, list[dict]] = defaultdict(list)
    for c in cycles:
        cycles_by_block[c["block"]].append(c)
    for v in cycles_by_block.values():
        v.sort(key=lambda c: c["t0"])

    rows: list[dict] = []
    for idx, imp in enumerate(impacts, start=1):
        t = imp["t"]
        row = {k: "" for k in FIELDS}
        row.update({
            "point_id": f"{ds['source']}:{video}:{imp['impact_id']}",
            "source": ds["source"],
            "video": video,
            "video_num": ds["video_num"],
            "impact_id": imp["impact_id"],
            "series_id": imp.get("series_id", ""),
            "t_video": t,
            "t_real": t / K,
            "z_table_mm": imp.get("z_table", float("nan")),
            "v_table_mm_s": imp.get("v_table", float("nan")),
            "e": imp.get("e", float("nan")),
            "criterion": imp.get("criterion", ""),
            "A_med_video_mm": A_med,
            "A_expected_mm": A_expected,
            "A_expected_raw_mm": A_expected_raw,
            "A_expected_source": A_expected_source,
            "used_main": 0,
            "exclude_reason": "",
            "qc_flags": "",
        })

        # Поиск блока и цикла
        bi = None
        for j, bd in enumerate(block_data):
            if bd["t"][0] - 1e-9 <= t <= bd["t"][-1] + 1e-9:
                bi = j
                break
        cyc = None
        if bi is not None:
            for c in cycles_by_block.get(bi, []):
                if c["t0"] <= t < c["t1"]:
                    cyc = c
                    break
        if bi is None or cyc is None:
            row["exclude_reason"] = "no_cycle"
            row["qc_flags"] = "no_cycle"
            rows.append(row)
            continue

        bd = block_data[bi]
        zc = float(np.interp(t, bd["t"], bd["z_clean"]))
        tr = float(np.interp(t, bd["t"], bd["trend"]))
        h = zc - tr
        row["trend_mm"] = tr
        row["z_detr_mm"] = h
        row["h_mm"] = h
        row["cycle_id"] = cyc["cycle_id"]
        row["cycle_t0"] = cyc["t0"]
        row["cycle_t1"] = cyc["t1"]
        row["T_video_s"] = cyc["T"]
        row["f_real_hz"] = K / cyc["T"] if cyc["T"] > 0 else float("nan")
        row["f_source"] = "own_cycle" if cyc["valid"] else "invalid_cycle"
        row["cycle_n_frames"] = cyc["n"]
        row["cycle_valid_frac"] = cyc["valid_frac"]
        row["cycle_interp_frac"] = cyc["interp_frac"]
        row["cycle_offset_mm"] = cyc["offset"]
        row["A_mm"] = cyc["A"]
        row["A_fit_mm"] = cyc["A_fit"]
        A = cyc["A"]
        A_fit = cyc["A_fit"]
        if math.isfinite(A) and A > 0:
            row["A_ratio_median"] = A / A_med if math.isfinite(A_med) and A_med > 0 else float("nan")
            row["A_ratio_expected"] = A / A_expected if math.isfinite(A_expected) and A_expected > 0 else float("nan")
        if math.isfinite(A_fit) and A_fit > 0:
            row["A_ratio_fit"] = A / A_fit if math.isfinite(A) and A_fit > 0 else float("nan")
        ah, az = amp_flags.get(cyc["cycle_id"], (0, 0.0))
        row["amp_hampel_flag"] = ah
        row["amp_hampel_zscore"] = az

        # Скорость и знак
        v_meas = imp.get("v_table", float("nan"))
        v_used = v_meas
        cos_source = "measured_v"
        if not (math.isfinite(v_used) and abs(v_used) > 1e-9):
            grad = np.gradient(bd["z_detr"], bd["t"])
            v_used = float(np.interp(t, bd["t"], grad))
            cos_source = "fit_derivative"
        if not math.isfinite(v_used):
            v_used = 0.0
            cos_source = "missing_v"
        sign = 1 if v_used >= 0 else -1
        row["v_used_mm_s"] = v_used
        row["v_sign"] = sign
        row["cos_source"] = cos_source

        # Фаза от высоты
        clamp_flag = 0
        h_over_flag = 0
        s_raw = float("nan")
        s_used = float("nan")
        if math.isfinite(A) and A > 0:
            s_raw = h / A
            if abs(s_raw) > S_CLAMP:
                h_over_flag = 1
                s_used = math.copysign(1.0, s_raw)
            elif abs(s_raw) > 1.0:
                clamp_flag = 1
                s_used = math.copysign(1.0, s_raw)
            else:
                s_used = s_raw
            c = sign * math.sqrt(max(0.0, 1.0 - s_used * s_used))
            phi = math.degrees(math.atan2(s_used, c)) % 360.0
            row["s_raw"] = s_raw
            row["s_used"] = s_used
            row["cos_phi"] = c
            row["phase_deg"] = phi
            row["phase_time_deg"] = (360.0 * (t - cyc["t0"]) / cyc["T"]) % 360.0
            d = (phi - row["phase_time_deg"] + 180.0) % 360.0 - 180.0
            row["dphase_deg"] = d
        row["clamp_flag"] = clamp_flag
        row["h_over_A_flag"] = h_over_flag

        # Амплитудные флаги и used_main
        flags = []
        reasons = []
        if not cyc["valid"]:
            reasons.append("bad_cycle")
            flags.append(cyc["invalid_reason"] or "bad_cycle")
        if not (math.isfinite(A) and A > 0):
            reasons.append("no_amplitude")
            flags.append("no_amplitude")
        if math.isfinite(A):
            if A < AMP_ABS_MIN or A > AMP_ABS_MAX:
                reasons.append("amp_abs")
                flags.append("amp_abs")
            rmed = A / A_med if math.isfinite(A_med) and A_med > 0 else float("nan")
            rexp = A / A_expected if math.isfinite(A_expected) and A_expected > 0 else float("nan")
            rfit = A / A_fit if math.isfinite(A_fit) and A_fit > 0 else float("nan")
            if math.isfinite(rmed) and (rmed > AMP_ORDER_RATIO or rmed < 1.0 / AMP_ORDER_RATIO):
                reasons.append("amp_vs_median")
                flags.append("amp_vs_median")
            if math.isfinite(rexp) and (rexp > AMP_ORDER_RATIO or rexp < 1.0 / AMP_ORDER_RATIO):
                reasons.append("amp_vs_expected")
                flags.append("amp_vs_expected")
            if math.isfinite(rfit) and (rfit > AMP_ORDER_RATIO or rfit < 1.0 / AMP_ORDER_RATIO):
                reasons.append("amp_vs_fit")
                flags.append("amp_vs_fit")
            if ah and math.isfinite(rmed) and (
                    rmed > AMP_HAMPEL_EXCL_RATIO or rmed < 1.0 / AMP_HAMPEL_EXCL_RATIO):
                reasons.append("amp_hampel")
                flags.append("amp_hampel")
            elif ah:
                flags.append("amp_hampel_warn")
        if h_over_flag:
            reasons.append("h_over_A")
            flags.append("h_over_A")
        if clamp_flag:
            flags.append("clamped")
        if cos_source == "missing_v":
            reasons.append("no_v_sign")
            flags.append("no_v_sign")

        # уникальные причины в порядке приоритета
        seen = set()
        reasons_u = []
        for r in reasons:
            if r not in seen:
                seen.add(r)
                reasons_u.append(r)
        flags_u = []
        for f in flags:
            if f not in flags_u:
                flags_u.append(f)
        row["exclude_reason"] = reasons_u[0] if reasons_u else ""
        row["qc_flags"] = ";".join(flags_u)
        row["amp_flag"] = "excluded" if any(
            r in {"amp_abs", "amp_vs_median", "amp_vs_expected", "amp_vs_fit", "amp_hampel"}
            for r in reasons_u) else ("warn" if "amp_hampel_warn" in flags_u else "")
        row["used_main"] = int(not reasons_u)
        rows.append(row)

    # Отдельно: сохранение статистики Hampel на уровне видео
    for r in rows:
        r["_hampel_replaced"] = hampel_stats["replaced"]
        r["_hampel_frames"] = hampel_stats["frames"]
    return rows


def apply_1t(rows: list[dict]) -> None:
    """Строгий 1T: оба соседних интервала <10%; QC-соседи обязательны."""
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["source"], r["video"])].append(r)
    for key, rs in groups.items():
        rs.sort(key=lambda r: float(r["t_video"]))
        # T для 1T: свой валидный T, иначе медиана валидных T видео
        valid_T = [float(r["T_video_s"]) for r in rs
                   if r.get("T_video_s") not in ("", None)
                   and math.isfinite(num(r.get("T_video_s")))
                   and num(r.get("T_video_s")) > 0]
        T_fallback = float(np.median(valid_T)) if valid_T else float("nan")
        for r in rs:
            T = num(r.get("T_video_s"))
            r["_T_for_1t"] = T if math.isfinite(T) and T > 0 else T_fallback
            r["dt_left"] = ""
            r["T_left"] = ""
            r["ratio_left"] = ""
            r["is_1t_left"] = ""
            r["dt_right"] = ""
            r["T_right"] = ""
            r["ratio_right"] = ""
            r["is_1t_right"] = ""
        for i in range(len(rs) - 1):
            a, b = rs[i], rs[i + 1]
            dt = float(b["t_video"]) - float(a["t_video"])
            Ta = float(a["_T_for_1t"])
            Tb = float(b["_T_for_1t"])
            if not (math.isfinite(Ta) and math.isfinite(Tb) and Ta > 0 and Tb > 0):
                continue
            Tavg = 0.5 * (Ta + Tb)
            ratio = dt / Tavg
            is1 = int(abs(ratio - 1.0) < ONE_T_TOL)
            a["dt_right"] = dt
            a["T_right"] = Tavg
            a["ratio_right"] = ratio
            a["is_1t_right"] = is1
            b["dt_left"] = dt
            b["T_left"] = Tavg
            b["ratio_left"] = ratio
            b["is_1t_left"] = is1
        for i, r in enumerate(rs):
            left = (i > 0 and r.get("is_1t_left") == 1)
            right = (i < len(rs) - 1 and r.get("is_1t_right") == 1)
            r["one_t_strict_raw"] = int(left and right)
            r["one_t_any_raw"] = int(left or right)
            used_neighbors = True
            if i > 0:
                used_neighbors = used_neighbors and int(rs[i - 1]["used_main"]) == 1
            else:
                used_neighbors = False
            if i < len(rs) - 1:
                used_neighbors = used_neighbors and int(rs[i + 1]["used_main"]) == 1
            else:
                used_neighbors = False
            r["one_t_strict_main"] = int(
                left and right and int(r["used_main"]) == 1 and used_neighbors)
            r["one_t_published"] = int(r["source"] == "movie02_exp")
            r["one_t_main"] = int(
                (r["one_t_strict_main"] == 1)
                or (r["one_t_published"] == 1 and int(r["used_main"]) == 1)
            )


def main() -> None:
    CAD = STAGE / "cad"
    CAD.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict] = []
    hampel_by_video: dict[str, dict] = {}
    video_stats = []

    for v in range(1, 14):
        ds = load_movie04(v)
        cycles, blocks, hs = build_cycles(ds)
        rows = assign_points(ds, cycles, blocks, hs)
        all_rows.extend(rows)
        hampel_by_video[ds["video"]] = hs
        video_stats.append({
            "video": ds["video"], "source": ds["source"],
            "frames": len(ds["frames"]), "impacts": len(ds["impacts"]),
            "cycles": len(cycles), "cycles_valid": sum(c["valid"] for c in cycles),
            "hampel_replaced": hs["replaced"], "hampel_frames": hs["frames"],
            "hampel_frac": hs["frac"],
        })
        print(f"{ds['video']}: impacts={len(rows)}, cycles={len(cycles)}, "
              f"valid={sum(c['valid'] for c in cycles)}, "
              f"hampel={hs['replaced']}/{hs['frames']}")

    ds = load_movie02_exp()
    cycles, blocks, hs = build_cycles(ds)
    rows = assign_points(ds, cycles, blocks, hs)
    all_rows.extend(rows)
    hampel_by_video[ds["video"]] = hs
    video_stats.append({
        "video": ds["video"], "source": ds["source"],
        "frames": len(ds["frames"]), "impacts": len(ds["impacts"]),
        "cycles": len(cycles), "cycles_valid": sum(c["valid"] for c in cycles),
        "hampel_replaced": hs["replaced"], "hampel_frames": hs["frames"],
        "hampel_frac": hs["frac"],
    })
    print(f"{ds['video']} ({ds['source']}): impacts={len(rows)}, "
          f"cycles={len(cycles)}, hampel={hs['replaced']}/{hs['frames']}")

    apply_1t(all_rows)
    all_rows.sort(key=lambda r: (r["source"] != "movie04", r["video_num"], float(r["t_video"])))

    # Запись мастер-CSV
    with open(CAD / "all_points.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in all_rows:
            out = {}
            for k in FIELDS:
                v = r.get(k, "")
                if isinstance(v, str):
                    out[k] = v
                elif isinstance(v, (int, np.integer)):
                    out[k] = int(v)
                else:
                    out[k] = fmt(v)
            w.writerow(out)

    # Сводка
    total = len(all_rows)
    used = sum(int(r["used_main"]) for r in all_rows)
    reasons = Counter(r["exclude_reason"] for r in all_rows if int(r["used_main"]) == 0)
    by_video: dict[str, dict] = {}
    for v in sorted({r["video"] for r in all_rows}):
        vr = [r for r in all_rows if r["video"] == v]
        by_video[v] = {
            "source": vr[0]["source"] if vr else "",
            "n_impacts": len(vr),
            "n_used": sum(int(r["used_main"]) for r in vr),
            "n_excluded": sum(1 for r in vr if int(r["used_main"]) == 0),
            "n_1t_strict_raw": sum(int(r["one_t_strict_raw"]) for r in vr),
            "n_1t_strict_main": sum(int(r["one_t_strict_main"]) for r in vr),
            "n_1t_any_raw": sum(int(r["one_t_any_raw"]) for r in vr),
            "n_1t_published": sum(int(r["one_t_published"]) for r in vr),
            "n_1t_main": sum(int(r["one_t_main"]) for r in vr),
            "A_med_video_mm": next((float(r["A_med_video_mm"]) for r in vr
                                    if r["A_med_video_mm"] != ""), None),
            "A_expected_mm": next((float(r["A_expected_mm"]) for r in vr
                                   if r["A_expected_mm"] != ""), None),
            "A_expected_raw_mm": next((float(r["A_expected_raw_mm"]) for r in vr
                                       if r["A_expected_raw_mm"] != ""), None),
            "A_expected_source": next((r["A_expected_source"] for r in vr
                                       if r["A_expected_source"] != ""), None),
            "hampel": hampel_by_video.get(v, {}),
        }
    summary = {
        "stage": "stages/movie06",
        "method": {
            "height_phase": "h=A*sin(phi); cos(phi)=sign(v_table)*sqrt(1-(h/A)^2); phi=atan2(h/A,cos)",
            "amplitude": "A=(max(z_detr)-min(z_detr))/2 per cycle",
            "hampel": f"k={HAMPEL_K}, nsigma={HAMPEL_NSIGMA}, NaN-aware",
            "amp_hampel": f"k={AMP_HAMPEL_K}, nsigma={AMP_HAMPEL_NSIGMA}",
            "trend": "Savitzky-Golay, window ~2.2*T, poly 2",
            "one_t": f"both adjacent intervals, |dt/T_avg-1| < {ONE_T_TOL}",
            "slow_motion": K,
            "phase_zero": "upward crossing of mean (h=0, v_table>0)",
            "qc_order_ratio": AMP_ORDER_RATIO,
        },
        "totals": {
            "points": total,
            "used_main": used,
            "excluded": total - used,
            "exclude_reasons": dict(reasons),
            "one_t_strict_raw": sum(int(r["one_t_strict_raw"]) for r in all_rows),
            "one_t_strict_main": sum(int(r["one_t_strict_main"]) for r in all_rows),
            "one_t_any_raw": sum(int(r["one_t_any_raw"]) for r in all_rows),
            "one_t_published": sum(int(r["one_t_published"]) for r in all_rows),
            "one_t_main": sum(int(r["one_t_main"]) for r in all_rows),
        },
        "hampel": {
            "per_video": hampel_by_video,
            "total_replaced": sum(h["replaced"] for h in hampel_by_video.values()),
            "total_frames": sum(h["frames"] for h in hampel_by_video.values()),
            "max_frac_video": max(
                ({"video": v, "frac": h["frac"]} for v, h in hampel_by_video.items()),
                key=lambda x: x["frac"], default=None),
        },
        "by_video": by_video,
        "video_stats": video_stats,
        "checks": {
            "total_is_1175": total == 1175,
            "used_plus_excluded": used + (total - used) == total,
            "one_t_strict_main_subset_raw": all(
                int(r["one_t_strict_main"]) <= int(r["one_t_strict_raw"])
                for r in all_rows),
            "used_rows_have_phase": all(
                r["phase_deg"] != "" for r in all_rows if int(r["used_main"]) == 1),
            "used_rows_not_amp_order": all(
                not any(x in r["exclude_reason"]
                        for x in ("amp_abs", "amp_vs_median", "amp_vs_expected",
                                  "amp_vs_fit", "amp_hampel"))
                for r in all_rows if int(r["used_main"]) == 1),
            "all_rows_have_exclude_reason_or_used": all(
                int(r["used_main"]) == 1 or r["exclude_reason"] != ""
                for r in all_rows),
        },
    }
    (CAD / "summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")

    print("ИТОГО:", json.dumps(summary["totals"], indent=1, ensure_ascii=False))
    print("Hampel:", json.dumps(summary["hampel"], indent=1, ensure_ascii=False))
    print("checks:", json.dumps(summary["checks"], indent=1, ensure_ascii=False))
    for p in [CAD / "all_points.csv", CAD / "summary.json"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")


if __name__ == "__main__":
    main()
