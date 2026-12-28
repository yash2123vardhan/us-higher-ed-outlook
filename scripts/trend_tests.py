#!/usr/bin/env python3
"""Test the README's main trends. Writes output/trend_tests.csv.

    python scripts/trend_tests.py

Each test asks whether a pattern is larger than normal variation. None can show what caused it.
P-values are adjusted for the number of tests (Holm). Claims that lack the data to test are listed too.
"""
from __future__ import annotations

from itertools import combinations, product

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

import analysis as an

HISTORY = an.ROOT / "data" / "raw" / "unemployment_history.csv"
DESIGN_EFFECT = 2.0  # survey answers count for half, because weighted samples are less precise than simple random ones


def growth(s: pd.Series) -> pd.Series:
    return 100 * s.sort_index().astype(float).pct_change().dropna()


def outlier_p(past: pd.Series, new: float) -> float:
    """Two-sided p-value: does one new yearly change fit the spread of past ones?"""
    n = len(past)
    t = (new - past.mean()) / (past.std(ddof=1) * np.sqrt(1 + 1 / n))
    return float(2 * stats.t.sf(abs(t), n - 1))


def permutation_p(values: np.ndarray, late: int) -> float:
    """Exact two-sided p-value for the last `late` values having a different mean from the rest."""
    gap = lambda idx: abs(values[list(idx)].mean() - np.delete(values, list(idx)).mean())
    n, seen = len(values), None
    seen = gap(range(n - late, n))
    return float(np.mean([gap(c) >= seen - 1e-12 for c in combinations(range(n), late)]))


def sign_flip_p(diff: np.ndarray) -> float:
    """Exact two-sided p-value for paired differences centred on zero."""
    flips = np.array(list(product((1, -1), repeat=len(diff))))
    return float(np.mean(np.abs(flips @ diff) >= abs(diff.sum()) - 1e-9))


def proportions(p1: float, n1: float, p2: float, n2: float) -> tuple[float, float, float]:
    """95% range and p-value for a gap between two groups, in percentage points, with the design effect."""
    se = 100 * np.sqrt(DESIGN_EFFECT * (p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2))
    d = 100 * (p1 - p2)
    return d - 1.96 * se, d + 1.96 * se, float(2 * stats.norm.sf(abs(d) / se))


def same_people(p1: float, p2: float, n: int) -> tuple[float, float, float]:
    """The same people answered both questions. Uses the largest standard error any overlap allows."""
    se = 100 * np.sqrt(DESIGN_EFFECT / n) * (np.sqrt(p1 * (1 - p1)) + np.sqrt(p2 * (1 - p2)))
    d = 100 * (p1 - p2)
    return d - 1.96 * se, d + 1.96 * se, float(2 * stats.norm.sf(abs(d) / se))


def shift(h: pd.DataFrame, col: str, start: str = "2015-01") -> tuple[float, float, float, float]:
    """Change in a group's unemployment after ChatGPT, holding overall unemployment constant.

    Compares `start` to December 2019 with December 2022 onward. Newey-West errors, 12 lags.
    Overall unemployment must be held constant: gaps between groups widen by themselves when it is high.
    """
    use = h[((h.index >= start) & (h.index <= "2019-12")) | (h.index >= "2022-12")]
    x = np.column_stack([np.ones(len(use)), use.everyone_16_and_over, use.index >= "2022-12"]).astype(float)
    fit = sm.OLS(use[col].values, x).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    lo, hi = fit.conf_int()[2]
    return fit.params[2], lo, hi, float(fit.pvalues[2])


def run() -> pd.DataFrame:
    d = an.load()
    heads, use, mind = an.headcount(d["enrol"]), d["use"], d["mind"]
    intl = d["intl"][(d["intl"].metric == "students") & d["intl"].value.notna()]
    new = growth(intl[(intl.entity == "New international") & (intl.period >= "2015/16")].set_index("period").value)
    share = lambda who, metric, period, df=use: an.get(df, who, metric, period) / 100
    rows, fragile = [], set()
    add = lambda claim, effect, p, method, limit, lo=np.nan, hi=np.nan: rows.append(
        dict(claim=claim, effect=effect, ci_low=lo, ci_high=hi, p_value=p, method=method, main_limit=limit))

    past = new.drop(["2020/21", "2021/22", "2025/26"])
    add("The 2025/26 fall in new international students is unusual", f"{new['2025/26']:.1f}% against a past average of {past.mean():+.1f}%",
        outlier_p(past, new["2025/26"]), "Prediction test against earlier yearly changes", f"The fall is a real count. Only {len(past)} normal years show what is usual; pandemic years are left out")

    g = growth(heads["All institutions"])
    add("Total enrollment changed direction after 2022", f"{g[:'2022'].mean():+.1f}% a year to 2022, {g['2023':].mean():+.1f}% after",
        permutation_p(g.values, 2), "Exact permutation test on yearly growth", "Only two years of recovery, and the test treats years as independent")

    diff = growth(heads["Public 4-year"]) - growth(heads["Public 2-year"])
    add("Public four-year colleges outgrew two-year colleges", f"{diff.mean():+.1f} points a year", sign_flip_p(diff.values),
        "Exact sign-flip test on paired yearly growth", "Some two-year colleges were reclassified as four-year, which enlarges the gap")

    foreign = d["enrol"][d["enrol"].metric == "nonresident_headcount"].pivot(index="period", columns="entity", values="value")
    diff = growth(foreign["Graduate"]) - growth(foreign["Undergraduate"])
    add("International graduate enrollment outgrew undergraduate", f"{diff.mean():+.1f} points a year", sign_flip_p(diff.values),
        "Exact sign-flip test on paired yearly growth", "Data end in fall 2024, before the 2025/26 fall")

    h = pd.read_csv(HISTORY, index_col="month")
    for col, name in (("graduates_25_and_over", "Graduate unemployment is higher after ChatGPT than overall unemployment explains"),
                      ("ages_20_to_24", "Unemployment at ages 20 to 24 is higher after ChatGPT than overall unemployment explains")):
        b, lo, hi, p = shift(h, col)
        b18, _, _, p18 = shift(h, col, "2018-01")
        fragile |= {name} if p18 >= 0.05 else set()
        add(name, f"{b:+.2f} points; {b18:+.2f} against 2018-2019 only (p = {p18:.2f})", p, "Newey-West regression holding overall unemployment constant, 2015-2019 against December 2022 on",
            "Timing only: interest rates and the post-pandemic job market changed too", lo, hi)

    for metric, name in (("paste_with_little_editing", "Students say peers paste AI text far more than they do"),
                         ("draft_essays", "Students say peers draft essays with AI far more than they do")):
        a, b = share("Peers", metric, "2026"), share("Self", metric, "2026")
        lo, hi, p = same_people(a, b, 1003)
        add(name, f"{100 * (a - b):+.1f} points", p, "Same-respondent test with the largest possible error", "Self-reported; neither answer is the true rate", lo, hi)

    users = 0.62  # share using AI for homework in the same survey
    a, b = share("Non-users", "ai_harms_critical_thinking", "2025-12"), share("AI users", "ai_harms_critical_thinking", "2025-12")
    lo, hi, p = proportions(a, 1214 * (1 - users), b, 1214 * users)
    add("Non-users worry more than users that AI harms critical thinking", f"{100 * (a - b):+.0f} points", p, "Two-group test, group sizes estimated",
        "Group sizes estimated from the 62% who use AI; a belief, not a measured effect", lo, hi)

    a, b = share("Men", "changed_major", "2025", mind), share("Women", "changed_major", "2025", mind)
    lo, hi, p = proportions(a, 3801 * 0.3, b, 3801 * 0.7)
    add("Men changed major because of AI more than women", f"{100 * (a - b):+.0f} points", p, "Two-group test, cautious group sizes",
        "An online panel, not a random sample. Assumes only 30% of respondents were men, because the split was not found", lo, hi)

    df = pd.DataFrame(rows)
    df["p_adjusted"] = multipletests(df.p_value, method="holm")[1]
    df["result"] = np.where(df.p_adjusted < 0.05, "Supported", np.where(df.p_value < 0.05, "Weak", "Not shown"))
    df.loc[df.claim.isin(fragile) & (df.result == "Supported"), "result"] = "Weak"  # depends on the comparison years
    return df


UNTESTED = {
    "AI caused the fall in computer science enrollment": "Needs enrollment by major over many years. Only two yearly changes are in the data",
    "AI use causes cheating": "The survey compares different students at one time, so it cannot show cause",
    "Homework use rose from 48% to 62%": "The sample size of the May 2025 survey was not found",
    "AI weakens thinking in the long run": "No study in the data follows students for years",
}


def main() -> None:
    df = run()
    extra = pd.DataFrame([dict(claim=c, result="Cannot be tested", main_limit=why) for c, why in UNTESTED.items()])
    out = pd.concat([df, extra], ignore_index=True)
    out = out[["claim", "result", "effect", "ci_low", "ci_high", "p_value", "p_adjusted", "method", "main_limit"]]
    out.round({"ci_low": 2, "ci_high": 2, "p_value": 4, "p_adjusted": 4}).to_csv(an.OUT / "trend_tests.csv", index=False, lineterminator="\n")
    print(out[["claim", "result", "effect", "ci_low", "ci_high", "p_value", "p_adjusted"]].to_string())


if __name__ == "__main__":
    main()
