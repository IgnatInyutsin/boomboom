#!/usr/bin/env python3
"""Схема высотной фазы: h/A=sin(phi), cos(phi) и знак движения."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
STAGE = HERE.parent
FIG = STAGE / "fig"
PIC = STAGE / "pic"


def main() -> None:
    phi = np.linspace(0.0, 360.0, 721)
    rad = np.radians(phi)
    h = np.sin(rad)
    c = np.cos(rad)
    fig, ax = plt.subplots(figsize=(11.0, 5.8), dpi=220)
    ax.axhspan(-1.15, 0.0, color="#fde0dd", alpha=0.25)
    ax.axhspan(0.0, 1.15, color="#e5f5e0", alpha=0.35)
    ax.plot(phi, h, color="#1f77b4", linewidth=2.4, label="h/A = sin φ")
    ax.plot(phi, c, color="#d62728", linewidth=1.6, linestyle="--",
            label="cos φ (знак движения)")
    ax.axhline(0.0, color="#444444", linewidth=0.9)
    ax.axhline(1.0, color="#888888", linewidth=0.6, linestyle=":")
    ax.axhline(-1.0, color="#888888", linewidth=0.6, linestyle=":")
    for x, lab in [(0, "0°\nсреднее,\nвверх"), (90, "90°\nверх"),
                   (180, "180°\nсреднее,\nвниз"), (270, "270°\nниз"),
                   (360, "360°\nсреднее,\nвверх")]:
        ax.axvline(x, color="#666666", linewidth=0.7, linestyle=":")
        ax.text(x, 1.08, lab, ha="center", va="bottom", fontsize=8)
    ax.set_xlim(0, 360)
    ax.set_ylim(-1.15, 1.30)
    ax.set_xticks(np.arange(0, 361, 45))
    ax.set_yticks([-1, 0, 1])
    ax.set_xlabel("φ, °")
    ax.set_ylabel("h/A  и  cos φ")
    ax.set_title("Схема фазы: 0° — среднее положение при движении вверх; "
                 "cos φ>0 — вверх, cos φ<0 — вниз", fontsize=11)
    ax.grid(True, color="#e0e0e0", linewidth=0.6)
    ax.legend(loc="lower left", fontsize=8.5)
    ax.text(0.99, 0.02,
            "h = A·sin φ\ncos φ = sign(v)·sqrt(1−(h/A)²)\nφ = atan2(h/A, cos φ)",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5,
            family="monospace",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                      edgecolor="#bbbbbb", alpha=0.92))
    fig.tight_layout()
    fig.savefig(FIG / "phase_scheme.svg")
    fig.savefig(PIC / "phase_scheme.png")
    plt.close(fig)
    for p in [FIG / "phase_scheme.svg", PIC / "phase_scheme.png"]:
        assert p.exists() and p.stat().st_size > 0, p
        print(p.relative_to(STAGE), p.stat().st_size, "байт")


if __name__ == "__main__":
    main()
