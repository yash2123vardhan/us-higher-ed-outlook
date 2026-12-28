#!/usr/bin/env python3
"""Refresh docs/live.json, the data behind the live page (docs/index.html).

    python scripts/update_live.py

- Student numbers come from data/processed/ (run scripts/fetch_data.py first).
- Job-market figures come from the free Bureau of Labor Statistics API, which needs no key.

If the API fails, the last good figures are kept. The file changes only when the data does.
"""
from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data" / "processed", ROOT / "docs" / "live.json"
BLS = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
JOBS = {"graduates": "LNS14027662", "everyone": "LNS14000000"}  # unemployment rates, seasonally adjusted
STUDENTS = {"new_international": "New international", "all_international": "All international",
            "all_us": "All US higher education"}
FIRST = "2015/16"


def parse_bls(raw: bytes) -> dict[str, float]:
    """Monthly values as {"2026-11": 2.9}."""
    payload = json.loads(raw)
    if payload.get("status") != "REQUEST_SUCCEEDED":
        raise ValueError(f"BLS: {payload.get('message') or payload.get('status')}")
    out = {f"{d['year']}-{d['period'][1:]}": float(d["value"]) for d in payload["Results"]["series"][0]["data"]
           if re.fullmatch(r"M(0[1-9]|1[0-2])", d["period"]) and re.fullmatch(r"\d+(\.\d+)?", d["value"])}
    if not out or not all(0 < v < 30 for v in out.values()):
        raise ValueError("BLS: no usable values")
    return dict(sorted(out.items()))


def fetch(series: str) -> dict[str, float]:
    req = urllib.request.Request(BLS + series, headers={"User-Agent": "us-higher-ed-outlook (open research project)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return parse_bls(resp.read())


def students() -> dict[str, dict[str, int]]:
    df = pd.read_csv(DATA / "international_contribution.csv", dtype={"period": str})
    df = df[(df.metric == "students") & (df.period >= FIRST) & df.period.str.contains("/") & df.value.notna()]
    return {k: {p: int(v) for p, v in df[df.entity == name].sort_values("period")[["period", "value"]].values}
            for k, name in STUDENTS.items()}


def main() -> None:
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    new = {"students": students(), "unemployment": {}, "errors": {}}
    for key, series in JOBS.items():
        try:
            new["unemployment"][key] = fetch(series)
        except Exception as exc:  # keep the last good figures, but say so
            new["errors"][key] = type(exc).__name__
            print(f"WARNING: {key}: {type(exc).__name__}: {exc}")
            if key in old.get("unemployment", {}):
                new["unemployment"][key] = old["unemployment"][key]
    if new == {k: v for k, v in old.items() if k != "updated"}:
        print("No change.")
        return
    new["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(new, indent=1) + "\n")
    print(f"Saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
