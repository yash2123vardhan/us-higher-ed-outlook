#!/usr/bin/env python3
"""Build data/processed/ from the live IPEDS API and the released snapshots.

    python scripts/fetch_data.py             # live API, then snapshots
    python scripts/fetch_data.py --offline   # snapshots and the last good API pull

LIVE      Urban Institute Education Data Portal (IPEDS). Free, no key.
SNAPSHOT  NSC, IIE Open Doors, NAFSA, Lumina-Gallup, Handshake and others publish reports,
          not open APIs. Their figures sit in data/raw/ with a source and date on each row.

"Live" means fetched on demand. IPEDS itself is annual and runs years behind.
If the API fails, the last good pull in data/raw/ipeds_live.csv is used.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"
LIVE = RAW / "ipeds_live.csv"
API = "https://educationdata.urban.org/api/v1/college-university/ipeds"
COLUMNS = ["record_id", "topic", "entity", "metric", "period", "value", "unit", "status", "source_tier",
           "source_name", "source_date", "source_url", "notes"]
STATUSES = {"REPORTED", "DERIVED", "[EST]", "UNCONFIRMED", "NOT_FOUND"}
OUTPUTS = {"snapshot_enrollment": "enrollment_trends", "snapshot_international": "international_contribution",
           "snapshot_mindset": "student_ai_mindset", "snapshot_ai_use": "ai_use_and_learning"}
FIRST_YEAR = 2010
ALL, NONRESIDENT = 99, 8  # IPEDS codes: every student; nonresident (international)


# ---------------------------------------------------------------- live
def get_json(url: str, tries: int = 3) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "us-higher-ed-outlook (open research project)"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code < 500 or attempt == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == tries - 1:
                raise
        time.sleep(3 * (attempt + 1))
    raise RuntimeError("unreachable")


def pull(path: str, **filters) -> pd.DataFrame:
    """Read every page of one endpoint."""
    url = f"{API}/{path}/" + (f"?{urllib.parse.urlencode(filters)}" if filters else "")
    rows = []
    while url:
        page = get_json(url)
        rows += page["results"]
        url = page.get("next")
    return pd.DataFrame(rows)


def sector(row) -> str | None:
    if row.inst_control == 1:
        return {4: "Public 4-year", 2: "Public 2-year"}.get(row.institution_level)
    if row.inst_control == 2:
        return "Private nonprofit 4-year" if row.institution_level == 4 else None
    return "Private for-profit" if row.inst_control == 3 else None


def summarise(enrolled: pd.DataFrame, directory: pd.DataFrame, year: int) -> list[tuple]:
    """Totals for degree-granting colleges in the 50 states and DC."""
    d = directory[(directory.degree_granting == 1) & directory.fips.le(56)]
    df = enrolled.merge(d[["unitid", "inst_control", "institution_level"]], on="unitid")
    df = df[df.enrollment_fall.ge(0)]  # negative codes mean missing
    everyone, foreign = df[df.race == ALL], df[df.race == NONRESIDENT]
    out = [("All institutions", "fall_headcount", everyone.enrollment_fall.sum())]
    for level, part in everyone.groupby("level"):
        out.append((level, "fall_headcount", part.enrollment_fall.sum()))
    for name, part in everyone.groupby(everyone.apply(sector, axis=1)):
        out.append((name, "fall_headcount", part.enrollment_fall.sum()))
    out.append(("All institutions", "nonresident_headcount", foreign.enrollment_fall.sum()))
    for level, part in foreign.groupby("level"):
        out.append((level, "nonresident_headcount", part.enrollment_fall.sum()))
    return [(e, m, str(year), int(v)) for e, m, v in out]


def fetch_ipeds(last_year: int) -> pd.DataFrame:
    rows, failures = [], []
    for year in range(FIRST_YEAR, last_year + 1):
        try:
            directory = pull(f"directory/{year}")
            parts = []
            for level in ("undergraduate", "graduate"):
                for race in (ALL, NONRESIDENT):
                    part = pull(f"fall-enrollment/{year}/{level}/race/sex", race=race, sex=ALL, ftpt=ALL)
                    if part.empty:
                        raise ValueError(f"no rows for {level}, race {race}")
                    # keep one total row per college, whichever breakdown columns this year has
                    for col in ("class_level", "degree_seeking"):
                        if col in part and part[col].eq(ALL).any():
                            part = part[part[col] == ALL]
                    part = part.drop_duplicates("unitid")
                    parts.append(part.assign(level=level.capitalize(), race=race))
            rows += summarise(pd.concat(parts), directory, year)
            print(f"  {year}: ok")
        except (urllib.error.HTTPError, ValueError, KeyError, AttributeError) as exc:
            failures.append(year)
            print(f"  {year}: not available ({type(exc).__name__}: {exc})")
    if not rows:
        raise RuntimeError("the API returned no usable years")
    df = pd.DataFrame(rows, columns=["entity", "metric", "period", "value"])
    df["fetched"] = date.today().isoformat()
    return df


def check_live(live: pd.DataFrame, snapshot: pd.DataFrame, tolerance: float = 0.03) -> pd.DataFrame:
    """Compare the API totals with the official NCES table, year by year."""
    keys = ["entity", "metric", "period"]
    both = live.merge(snapshot[snapshot.source_tier == "primary"][keys + ["value"]], on=keys, suffixes=("_api", "_nces"))
    both["gap_pct"] = 100 * (both.value_api / both.value_nces - 1)
    worst = both[both.gap_pct.abs() > 100 * tolerance]
    if both.empty or len(worst) > 0.1 * len(both):
        raise ValueError(f"API totals do not match NCES: {len(worst)} of {len(both)} are off by more than "
                         f"{tolerance:.0%}\n{worst.head(12).to_string(index=False)}")
    return both


def live_rows(live: pd.DataFrame) -> pd.DataFrame:
    df = live.copy()
    df["record_id"] = [f"L{i + 1:03d}" for i in range(len(df))]
    df["topic"], df["unit"], df["status"] = "enrollment", "students", "DERIVED"
    df["source_tier"], df["source_name"] = "primary", "IPEDS via Urban Institute Education Data Portal"
    df["source_date"], df["source_url"] = df.pop("fetched"), "https://educationdata.urban.org/documentation/colleges.html"
    df["notes"] = "Summed over degree-granting colleges in the 50 states and DC"
    return df[COLUMNS]


# ---------------------------------------------------------------- snapshots
def load_snapshot(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / f"{name}.csv", dtype={"period": str})
    problems = []
    if list(df.columns) != COLUMNS:
        problems.append("columns differ from the schema")
    if set(df.status) - STATUSES:
        problems.append(f"unknown status {set(df.status) - STATUSES}")
    if (df.value.isna() & (df.status != "NOT_FOUND")).any():
        problems.append("a blank value is not marked NOT_FOUND")
    if (df.value.notna() & ~df.source_url.fillna("").str.startswith("https://")).any():
        problems.append("a value has no source link")
    if df.record_id.duplicated().any() or df.duplicated(["topic", "entity", "metric", "period"]).any():
        problems.append("duplicate rows")
    if problems:
        raise ValueError(f"{name}: " + "; ".join(problems))
    return df


def build(live: pd.DataFrame | None) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for raw, out in OUTPUTS.items():
        df = load_snapshot(raw).assign(access="snapshot")
        if raw == "snapshot_enrollment" and live is not None:
            extra = live_rows(live).assign(access="live_api")
            keys = ["topic", "entity", "metric", "period"]
            # a live row fills a gap or replaces a rounded secondary figure, never the NCES table itself
            keep = df[(df.source_tier == "primary") & df.value.notna()][keys].apply(tuple, axis=1)
            extra = extra[~extra[keys].apply(tuple, axis=1).isin(keep)]
            df = df[~df[keys].apply(tuple, axis=1).isin(extra[keys].apply(tuple, axis=1))]
            df = pd.concat([df, extra], ignore_index=True)
        df.to_csv(PROCESSED / f"{out}.csv", index=False, lineterminator="\n")
        print(f"{out}.csv: {len(df)} rows ({df.access.eq('live_api').sum()} live, {df.value.isna().sum()} not found)")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--offline", action="store_true", help="do not call the API")
    args = p.parse_args()
    if not args.offline:
        print("Fetching IPEDS from the Education Data Portal...")
        try:
            live = fetch_ipeds(date.today().year - 1)
            check_live(live, load_snapshot("snapshot_enrollment"))
            old = pd.read_csv(LIVE, dtype={"period": str}) if LIVE.exists() else None
            same = old is not None and old.drop(columns="fetched").equals(live.drop(columns="fetched"))
            if not same:
                live.to_csv(LIVE, index=False, lineterminator="\n")
        except Exception as exc:  # fall back, but say so
            print(f"WARNING: live fetch failed, using the last good pull. {type(exc).__name__}: {exc}")
    build(pd.read_csv(LIVE, dtype={"period": str}) if LIVE.exists() else None)


if __name__ == "__main__":
    main()
