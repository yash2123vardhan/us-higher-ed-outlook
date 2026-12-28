#!/usr/bin/env python3
"""Draw output/live_report.png, the picture at the top of the README.

    python scripts/live_report.py

It uses docs/live.json, the same file the Power BI report reads. The daily GitHub job runs it.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

import analysis as an

LIVE = an.ROOT / "docs" / "live.json"
SERIES = (("graduates", an.BLUE, "College graduates, 25+"), ("everyone", an.YELLOW, "All workers, 16+"))


def headline(live: dict) -> list[tuple[str, str]]:
    """The three figures printed above the charts, each with its period."""
    new, jobs = live["students"]["new_international"], live["unemployment"]["graduates"]
    first, last, month = min(new), max(new), max(jobs)
    change = 100 * (new[last] / new[first] - 1)
    return [(f"{new[last]:,}", f"new international students, {last}"),
            (f"{change:+.0f}%", f"change since {first}"),
            (f"{jobs[month]:.1f}%", f"graduate unemployment, {date.fromisoformat(month + '-01'):%B %Y}")]


def draw(live: dict, out: Path) -> None:
    an.style()
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.6))
    fig.subplots_adjust(left=0.06, right=0.97, top=0.60, bottom=0.17, wspace=0.16)
    fig.text(0.03, 0.93, "US higher education: live report", fontsize=16, fontweight="bold")
    for x, (value, label) in zip((0.03, 0.37, 0.66), headline(live)):
        fig.text(x, 0.795, value, fontsize=25, fontweight="bold")
        fig.text(x, 0.745, label, color=an.MUTED)

    new = live["students"]["new_international"]
    bars = left.bar(list(new), [v / 1e3 for v in new.values()], color=an.BLUE, width=0.72)
    left.bar_label(bars, fmt="%.0f", padding=2, fontsize=9)
    left.set_xticks(range(0, len(new), 2), list(new)[::2])
    left.set_title("New international students each year, thousands", loc="left", fontsize=11)
    left.grid(axis="x", visible=False)

    for key, color, name in SERIES:
        rates = live["unemployment"][key]
        right.plot([date.fromisoformat(m + "-01") for m in rates], list(rates.values()), color=color, lw=2.2, label=name)
        right.annotate(f"{list(rates.values())[-1]:.1f}", (date.fromisoformat(max(rates) + "-01"), rates[max(rates)]),
                       xytext=(6, 0), textcoords="offset points", va="center")
    right.set_ylim(0, None)
    right.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
    right.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    right.set_title("Unemployment rate, %", loc="left", fontsize=11)
    right.legend(frameon=False, loc="lower left", ncols=2)

    fig.text(0.03, 0.035, "Sources: IIE Open Doors (yearly, each November); Bureau of Labor Statistics (monthly, seasonally adjusted). "
             "Checked daily.", color=an.MUTED, fontsize=9)
    fig.savefig(out, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    draw(json.loads(LIVE.read_text(encoding="utf-8")), an.OUT / "live_report.png")
    print("Saved output/live_report.png")
