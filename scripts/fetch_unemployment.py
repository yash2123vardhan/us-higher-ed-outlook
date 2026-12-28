#!/usr/bin/env python3
"""Save monthly US unemployment rates since 2015 in data/raw/unemployment_history.csv.

    python scripts/fetch_unemployment.py

Source: the free Bureau of Labor Statistics API, no key. If it fails, the last good file is kept.
"""
from __future__ import annotations

import json
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

from update_live import parse_bls

OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "unemployment_history.csv"
API = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
SERIES = {"LNS14027662": "graduates_25_and_over", "LNS14000000": "everyone_16_and_over", "LNS14000036": "ages_20_to_24"}
FIRST = 2015


def parse_many(raw: bytes) -> dict[str, dict[str, float]]:
    """One reply can hold several series."""
    reply = json.loads(raw)
    return {SERIES[s["seriesID"]]: parse_bls(json.dumps({"status": reply.get("status"), "message": reply.get("message"),
                                                         "Results": {"series": [s]}}).encode())
            for s in reply.get("Results", {}).get("series", [])}


def fetch(first: int, last: int) -> dict[str, dict[str, float]]:
    body = json.dumps({"seriesid": list(SERIES), "startyear": str(first), "endyear": str(last)}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json",
                                                          "User-Agent": "us-higher-ed-outlook (open research project)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return parse_many(resp.read())


def main() -> None:
    parts, year = [], FIRST
    try:
        while year <= date.today().year:  # the API returns at most ten years a call
            parts.append(pd.DataFrame(fetch(year, min(year + 9, date.today().year))))
            year += 10
        df = pd.concat(parts).sort_index()
        if set(df) != set(SERIES.values()) or len(df) < 120:
            raise ValueError("incomplete reply")
    except Exception as exc:  # keep the last good file, but say so
        print(f"WARNING: unemployment history not updated. {type(exc).__name__}: {exc}")
        return
    df.rename_axis("month")[list(SERIES.values())].to_csv(OUT, lineterminator="\n")
    print(f"Saved {len(df)} months, {df.index[0]} to {df.index[-1]}")


if __name__ == "__main__":
    main()
