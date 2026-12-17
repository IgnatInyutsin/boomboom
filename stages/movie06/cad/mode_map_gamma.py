#!/usr/bin/env python3
"""Медианное Γ = A·ω²/g по видео при ФИКСИРОВАННОЙ A=5 мм.

Меняется только частота f; измеренная A_mm для Γ не используется
(она нужна только для QC трека).
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ALL_POINTS = HERE / "all_points.csv"
G = 9.81
A_FIXED_M = 0.005  # 5 мм — половина полного хода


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


def video_gamma() -> dict[str, float]:
    vals = defaultdict(list)
    for r in csv.DictReader(open(ALL_POINTS, encoding="utf-8-sig")):
        if r.get("source") != "movie04" or r.get("used_main") != "1":
            continue
        f = num(r.get("f_real_hz"))
        if not (math.isfinite(f) and f > 0):
            continue
        vals[r["video"]].append(A_FIXED_M * (2.0 * math.pi * f) ** 2 / G)
    return {v: float(np.median(a)) for v, a in vals.items() if a}
