#!/usr/bin/env python3
"""Add today's row to data/daily_log.csv.

    python scripts/daily_log.py

One row per day (Chicago date), copied from docs/live.json. It shows what each source
said on that day, so new releases and later revisions can be traced.
A second run on the same day changes nothing.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
LIVE, LOG = ROOT / "docs" / "live.json", ROOT / "data" / "daily_log.csv"


def row(live: dict, now: datetime) -> dict:
    out = {"date": f"{now:%Y-%m-%d}"}
    for key in ("graduates", "everyone"):
        series = live["unemployment"][key]
        month = max(series)
        out |= {f"{key}_latest_month": month, f"{key}_unemployment_pct": series[month]}
    year = max(live["students"]["new_international"])
    return out | {"students_latest_year": year,
                  "new_international_students": live["students"]["new_international"][year],
                  "sources_failed": " ".join(sorted(live["errors"]))}


def add(log: Path, new: dict) -> bool:
    """Append the row unless its date is already there."""
    old = list(csv.DictReader(log.open(encoding="utf-8"))) if log.exists() else []
    if any(r["date"] == new["date"] for r in old):
        return False
    with log.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(new), lineterminator="\n")
        w.writeheader()
        w.writerows(old + [new])
    return True


if __name__ == "__main__":
    live = json.loads(LIVE.read_text(encoding="utf-8"))
    done = add(LOG, row(live, datetime.now(ZoneInfo("America/Chicago"))))
    print("Logged today." if done else "Today is already logged.")
