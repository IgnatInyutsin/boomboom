# video6 pipeline — зафиксирован

Дата: 2026-12-09  
Снимок: [`pipeline/`](./pipeline/)  
SHA256 всех `.py` / `.json` / `.txt` в `pipeline/`:
`f4fac468d380a2bdd60e080381bf3600bbccafad98e36de9f3dc8000a040ef82`

Pipeline собран из обновлённого video5: `edge_line.py`, ректификация,
`run_tilted.py`, параметризованный
[`pipeline/track_ball_v6.py`](./pipeline/track_ball_v6.py) с prior
`cad/prior_core.csv` (DP-центр тёмного ядра). Кромка: наклон −1.473°,
4559/4559 валидных.

Полный прогон 0…160 с: покрытие 0.995 (4399 видимых, 23 absent,
10 interp), `D≈24 px`, r=12, s=2.4. **Свободного полёта нет**:
0 участков >2.5 мм, 44 касания, e=0.371 — диагностика, `k_traj` N/A.
Статус: **WARN** (не SKIPPED); автоматический FAIL — из-за N/A физики.
