#!/usr/bin/env python3
"""Стоимость текущей сессии OpenCode из локальной БД."""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "cost.json"
DB = Path(os.path.expanduser("~/.local/share/opencode/opencode.db"))
RATE_INPUT = 0.15 / 1_000_000
RATE_CACHED = 0.003 / 1_000_000
RATE_OUTPUT = 0.60 / 1_000_000


def main() -> None:
    sid = os.environ.get("OPENCODE_SESSION_ID", "")
    if not sid:
        raise SystemExit("OPENCODE_SESSION_ID не задан")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute(
        "select data from session_message where session_id=? and type='assistant'",
        (sid,),
    ).fetchall()
    input_t = cached_t = output_t = reasoning_t = 0
    exact_cost = 0.0
    n = 0
    for r in rows:
        d = json.loads(r["data"])
        tok = d.get("tokens") or {}
        cache = tok.get("cache") or {}
        input_t += int(tok.get("input") or 0)
        cached_t += int(cache.get("read") or 0)
        output_t += int(tok.get("output") or 0)
        reasoning_t += int(tok.get("reasoning") or 0)
        exact_cost += float(d.get("cost") or 0.0)
        n += 1
    out_tokens = output_t + reasoning_t
    cost_in = input_t * RATE_INPUT
    cost_cached = cached_t * RATE_CACHED
    cost_out = out_tokens * RATE_OUTPUT
    total_tokens = input_t + cached_t + out_tokens
    result = {
        "session_id": sid,
        "assistant_messages": n,
        "tokens": {
            "input_uncached": input_t,
            "cached_input": cached_t,
            "output": output_t,
            "reasoning": reasoning_t,
            "output_including_reasoning": out_tokens,
            "total": total_tokens,
        },
        "cost_usd": {
            "input_uncached": cost_in,
            "cached_input": cost_cached,
            "output_including_reasoning": cost_out,
            "sum_by_rates": cost_in + cost_cached + cost_out,
            "exact_session_cost": exact_cost,
        },
        "rates_usd_per_million": {
            "input_uncached": 0.15,
            "cached_input": 0.003,
            "output": 0.60,
        },
    }
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
