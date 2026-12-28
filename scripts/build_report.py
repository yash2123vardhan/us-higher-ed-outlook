#!/usr/bin/env python3
"""Build the interactive report: docs/report.json (data) and docs/report.html (page with a copy of the data inside).

    python scripts/build_report.py

The page loads the newest report.json from GitHub. If that is blocked, it shows the copy inside and says so.
"""
from __future__ import annotations

import json

import pandas as pd

import analysis as an
import trend_tests as tt

DOCS = an.ROOT / "docs"
TEMPLATE = an.ROOT / "scripts" / "report_template.html"
TASKS = {"explain_concepts": "Explain a concept", "practice_quizzes": "Make practice quizzes", "summarize_readings": "Summarize readings",
         "draft_essays": "Draft essays", "answers_without_understanding": "Get answers without understanding",
         "paste_with_little_editing": "Paste AI text with little editing"}
EFFECTS = {"14 experiments pooled, tested without AI": "Learning, 14 experiments", "AI built by the instructor, 19 universities": "Learning, instructor-built AI",
           "Critical thinking, 26 studies pooled": "Critical thinking, 26 studies"}


def data() -> dict:
    d = an.load()
    intl, use = d["intl"], d["use"]
    live = json.loads((DOCS / "live.json").read_text(encoding="utf-8"))
    heads = an.headcount(d["enrol"])
    h = pd.read_csv(tt.HISTORY)
    count = lambda who, year: int(an.get(intl, who, "students", year))
    split = {}
    for year in ("2024/25", "2025/26"):
        parts = {who: count(who, year) for who in ("Undergraduate", "Graduate", "OPT")}
        split[year] = parts | {"Non-degree": count("All international", year) - sum(parts.values())}
    both = intl[(intl.topic == "country") & (intl.metric == "students")].pivot(index="entity", columns="period", values="value").dropna()
    tests = pd.read_csv(an.OUT / "trend_tests.csv").astype(object)
    return {
        "updated": live["updated"][:10],
        "new": live["students"]["new_international"], "total": live["students"]["all_international"],
        "months": h.month.tolist(),
        "unemployment": {"College graduates, 25+": h.graduates_25_and_over.tolist(), "Ages 20 to 24": h.ages_20_to_24.tolist(),
                         "All workers, 16+": h.everyone_16_and_over.tolist()},
        "sectors": {s: {y: int(v) for y, v in heads[s].dropna().items()} for s in an.SECTORS},
        "split": split,
        "countries": {c: [int(r["2024/25"]), int(r["2025/26"])] for c, r in both.sort_values("2025/26", ascending=False).iterrows()},
        "tasks": {name: [an.get(use, who, t, "2026") for who in ("Self", "Peers")] for t, name in TASKS.items()},
        "effects": {name: [an.get(use, e, m, use[(use.entity == e) & (use.metric == "effect_sd")].period.iloc[0])
                           for m in ("effect_sd", "effect_ci_low", "effect_ci_high")] for e, name in EFFECTS.items()},
        "tests": [{k: r[k] for k in ("claim", "result", "effect", "p_adjusted", "main_limit")}
                  for r in tests.where(tests.notna(), None).to_dict("records")],
    }


def main() -> None:
    text = json.dumps(data(), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    (DOCS / "report.json").write_text(text + "\n", encoding="utf-8")
    page = TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", text.replace("<", "\\u003c"))
    (DOCS / "report.html").write_text(page, encoding="utf-8")
    print("Saved docs/report.json and docs/report.html")


if __name__ == "__main__":
    main()
