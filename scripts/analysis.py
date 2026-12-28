#!/usr/bin/env python3
"""Growth rates, major shifts, the 10-year scenarios and the charts.

    python scripts/analysis.py

Reads data/processed/ (run scripts/fetch_data.py first). Money is in billions of US dollars.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data" / "processed", ROOT / "output"
SECTORS = ["Public 4-year", "Public 2-year", "Private nonprofit 4-year", "Private for-profit"]
YEARS = 10


@dataclass(frozen=True)
class Assumptions:
    """Chosen by the author. None is an observed fact."""

    graduate_fall_by_2041: float = 0.13   # WICHE projection, spread evenly over 2025-2041
    traditional_share: float = 0.65       # domestic undergraduates who track high-school classes
    net_tuition: float = 10_000           # yearly net tuition per domestic undergraduate
    tuition_share: float = 0.55           # part of international spending that is tuition


@dataclass(frozen=True)
class Scenario:
    name: str
    intl_change: float         # yearly change in international students, 2027/28 to 2031/32
    participation_change: float  # yearly change in domestic college-going, all ten years


ASSUMPTIONS = Assumptions()
SCENARIOS = [Scenario("Baseline", 0.0, 0.0), Scenario("Moderate contraction", -0.05, -0.005),
             Scenario("Severe contraction", -0.10, -0.010)]


def load() -> dict[str, pd.DataFrame]:
    names = {"enrol": "enrollment_trends", "intl": "international_contribution", "mind": "student_ai_mindset",
             "use": "ai_use_and_learning"}
    return {k: pd.read_csv(DATA / f"{v}.csv", dtype={"period": str}) for k, v in names.items()}


def get(df: pd.DataFrame, entity: str, metric: str, period: str) -> float:
    hit = df[(df.entity == entity) & (df.metric == metric) & (df.period == period)]
    if len(hit) != 1 or pd.isna(hit.value.iloc[0]):
        raise KeyError(f"No value for {entity} / {metric} / {period}")
    return float(hit.value.iloc[0])


# ---------------------------------------------------------------- enrolment
def headcount(enrol: pd.DataFrame) -> pd.DataFrame:
    """NCES/IPEDS fall headcount, one column per group."""
    rows = enrol[(enrol.metric == "fall_headcount") & enrol.value.notna()]
    return rows.pivot(index="period", columns="entity", values="value").sort_index()


def peak_table(heads: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name in [c for c in ["All institutions", "Undergraduate", "Graduate", *SECTORS] if c in heads]:
        s = heads[name].dropna()
        if len(s) < 5:
            continue
        rows.append([name, s.idxmax(), s.max(), s.index[-1], s.iloc[-1], 100 * (s.iloc[-1] / s.iloc[0] - 1),
                     100 * (s.iloc[-1] / s.max() - 1), 100 * (s.iloc[-1] / s.iloc[-2] - 1)])
    cols = ["group", "peak_year", "peak", "latest_year", "latest", "change_since_first_pct", "change_from_peak_pct", "latest_yoy_pct"]
    return pd.DataFrame(rows, columns=cols).set_index("group")


def compound(*changes: float) -> float:
    """Combine yearly percentage changes."""
    return 100 * (np.prod([1 + c / 100 for c in changes]) - 1)


# ---------------------------------------------------------------- scenarios
def class_index(year: int, a: Assumptions) -> float:
    """High-school graduating class relative to the 2025 peak."""
    return 1 - a.graduate_fall_by_2041 * min(max(year - 2025, 0), 16) / 16


def simulate(d: dict[str, pd.DataFrame], s: Scenario, a: Assumptions) -> pd.DataFrame:
    """Yearly losses against a 2025/26 base. Year 1 is 2026/27, which uses NAFSA's estimate."""
    intl = d["intl"]
    spend0 = get(intl, "United States", "contribution", "2025/26")
    jobs_per_bn = get(intl, "United States", "jobs_supported", "2025/26") / spend0
    first = 1 + get(intl, "United States", "contribution_change", "2026/27") / spend0
    domestic0 = get(d["enrol"], "Undergraduate", "nsc_headcount", "2025") - get(intl, "Undergraduate", "students", "2025/26")
    level, rows = first, []
    for n in range(1, YEARS + 1):
        fall = 2025 + n
        if 2 <= n <= 6:
            level *= 1 + s.intl_change
        cohort = np.mean([class_index(y, a) for y in range(fall - 3, fall + 1)])
        rate = (1 + s.participation_change) ** n
        students = domestic0 * (a.traditional_share * cohort * rate + (1 - a.traditional_share) * rate)
        intl_loss = spend0 * (1 - level)
        domestic_loss = (domestic0 - students) * a.net_tuition / 1e9
        rows.append({"scenario": s.name, "year": f"{fall}/{str(fall + 1)[2:]}", "n": n,
                     "intl_students_pct": 100 * (level - 1), "domestic_students_lost": domestic0 - students,
                     "intl_spending_loss": intl_loss, "intl_tuition_loss": intl_loss * a.tuition_share,
                     "domestic_tuition_loss": domestic_loss,
                     "tuition_loss": intl_loss * a.tuition_share + domestic_loss,
                     "total_loss": intl_loss + domestic_loss,
                     "jobs_lost": (intl_loss + domestic_loss) * jobs_per_bn,
                     "jobs_lost_intl": intl_loss * jobs_per_bn})
    return pd.DataFrame(rows)


def scenario_table(sims: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, g in sims.groupby("scenario", sort=False):
        for n in (5, 10):
            r = g[g.n == n].iloc[0]
            rows.append([name, r.year, r.tuition_loss, r.intl_spending_loss, r.total_loss, r.jobs_lost,
                         g[g.n <= n].tuition_loss.sum()])
    return pd.DataFrame(rows, columns=["scenario", "year", "tuition_loss_bn", "intl_spending_loss_bn", "total_loss_bn",
                                       "jobs_lost", "cumulative_tuition_loss_bn"])


def sensitivity(d: dict[str, pd.DataFrame], a: Assumptions) -> pd.DataFrame:
    """Year-10 tuition loss in the moderate case when one assumption moves."""
    from dataclasses import replace
    tests = {"net_tuition": (7_000, 13_000), "traditional_share": (0.5, 0.8), "tuition_share": (0.45, 0.65),
             "graduate_fall_by_2041": (0.10, 0.16)}
    run = lambda b: simulate(d, SCENARIOS[1], b).tuition_loss.iloc[-1]
    return pd.DataFrame([[k, lo, hi, run(replace(a, **{k: lo})), run(a), run(replace(a, **{k: hi}))]
                         for k, (lo, hi) in tests.items()],
                        columns=["assumption", "low", "high", "loss_low", "loss_base", "loss_high"])


def cross_subsidy(d: dict[str, pd.DataFrame], a: Assumptions) -> dict[str, float]:
    intl = d["intl"]
    spend = get(intl, "United States", "contribution", "2025/26")
    enrolled = get(intl, "All international", "students", "2025/26") - get(intl, "OPT", "students", "2025/26")
    tuition = spend * 1e9 * a.tuition_share / enrolled
    peak = get(intl, "United States", "contribution", "2023/24")
    now = spend + get(intl, "United States", "contribution_change", "2026/27")
    return {"tuition_per_international_student": tuition, "domestic_students_to_replace_one": tuition / a.net_tuition,
            "tuition_gap_since_peak_bn": (peak - now) * a.tuition_share, "spending_gap_since_peak_bn": peak - now}


def talent(d: dict[str, pd.DataFrame], stay=(0.4, 0.7)) -> dict[str, float]:
    """STEM master's students no longer enrolled, and those who might have stayed to work."""
    now, change = (get(d["intl"], "Master's", m, "2025/26") for m in ("students", "yoy_pct"))
    lost = now / (1 + change / 100) - now
    stem = lost * get(d["intl"], "All international students", "stem_share", "2025/26") / 100
    return {"masters_lost": lost, "stem_masters_lost": stem, "stayers_low": stem * stay[0], "stayers_high": stem * stay[1]}


# ---------------------------------------------------------------- AI use and thinking
def ai_use_summary(use: pd.DataFrame) -> dict[str, float]:
    """How AI use relates to rule-breaking, flagged papers and beliefs."""
    cheat = lambda who: get(use, who, "submitted_ai_work_against_rules", "2024")
    flagged = [get(use, "Turnitin submissions", "over_80pct_ai_text", y) for y in ("2023", "2026")]
    paste = [get(use, who, "paste_with_little_editing", "2026") for who in ("Self", "Peers")]
    return {"rule_breaking_daily_vs_monthly_users_ratio": cheat("Daily AI users") / cheat("Monthly AI users"),
            "papers_mostly_ai_growth_ratio": flagged[1] / flagged[0], "paste_peers_minus_self_points": paste[1] - paste[0],
            "believe_harm_non_users_minus_users_points": get(use, "Non-users", "ai_harms_critical_thinking", "2025-12")
            - get(use, "AI users", "ai_harms_critical_thinking", "2025-12")}


# ---------------------------------------------------------------- charts
BG, INK, MUTED, GRID = "#191919", "#efefef", "#9c9c9c", "#303030"
BLUE, ORANGE, AQUA, YELLOW = "#338ced", "#e76624", "#00a888", "#d28e05"


def style() -> None:
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": INK,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "#474747",
        "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "axes.spines.top": False,
        "axes.spines.right": False, "font.size": 10, "font.family": "DejaVu Sans",
        "xtick.major.size": 0, "ytick.major.size": 0,
        "text.parse_math": False})


def finish(fig, name: str, title: str, subtitle: str, note: str) -> None:
    h = fig.get_figheight()
    fig.text(0.02, 1 - 0.18 / h, title, fontsize=15, weight="bold", va="top")
    fig.text(0.02, 1 - 0.52 / h, subtitle, fontsize=10, color=MUTED, va="top")
    fig.text(0.02, 0.12 / h, note, fontsize=8, color=MUTED, va="bottom")
    fig.tight_layout(rect=(0.01, 0.55 / h, 0.99, 1 - 0.85 / h), w_pad=3)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)


def bars(ax, labels, values, colors, fmt="{:+.1f}%") -> None:
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=colors, height=0.65)
    span = max(max(values), 0) - min(min(values), 0)
    for yi, v in zip(y, values):
        ax.text(v + (0.02 if v >= 0 else -0.02) * span, yi, fmt.format(v), va="center", ha="left" if v >= 0 else "right")
    ax.set_yticks(y, labels, color=INK)
    ax.set_xlim(min(min(values), 0) - (0.2 * span if min(values) < 0 else 0), max(max(values), 0) + 0.2 * span)
    ax.axvline(0, color="#707070", lw=1)
    ax.set_xticks([])
    ax.grid(False)
    ax.spines[["bottom", "left"]].set_visible(False)


def chart_enrolment(enrol: pd.DataFrame, heads: pd.DataFrame) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 6), width_ratios=[1, 1.15])
    total = heads["All institutions"].dropna() / 1e6
    years = total.index.astype(int)
    left.plot(years, total, color=BLUE, lw=2, marker="o", ms=4)
    left.text(years[0], total.iloc[0] + 0.12, f"{total.iloc[0]:.1f}m", ha="center")
    nsc = enrol[(enrol.entity == "All institutions") & (enrol.metric == "nsc_headcount")].set_index("period")["value"] / 1e6
    growth = get(enrol, "All institutions", "yoy_pct", "2026")
    nsc["2026"] = nsc["2025"] * (1 + growth / 100)
    left.plot(nsc.index.astype(int), nsc, color=ORANGE, lw=2, marker="o", ms=4)
    left.text(2026, nsc["2026"] + 0.15, f"{nsc['2026']:.1f}m", ha="center")
    low = total.idxmin()
    left.text(int(low), total[low] - 0.25, f"{total[low]:.1f}m in {low}", ha="center")
    left.text(2013.2, 20.75, "Official count (NCES)", color=INK)
    left.text(2022.6, 20.0, "Clearinghouse\n(different method)", color=INK, ha="center")
    left.set_ylim(17.8, 21.6)
    left.set_xlim(2009.3, 2027)
    left.set_xticks(range(2010, 2027, 4))
    left.set_title("All students, millions (axis does not start at zero)", loc="left", fontsize=10.5)
    left.grid(axis="x", visible=False)
    for name, color in zip(SECTORS, (BLUE, ORANGE, AQUA, YELLOW)):
        s = heads[name].dropna()
        idx = 100 * s / s.iloc[0]
        right.plot(idx.index.astype(int), idx, color=color, lw=2)
        right.text(int(idx.index[-1]) + 0.2, idx.iloc[-1], f"{name.replace('Private ', '').capitalize()}\n{idx.iloc[-1] - 100:+.0f}%", va="center", fontsize=9)
    right.axhline(100, color="#707070", lw=1)
    last = int(heads[SECTORS].dropna().index[-1])
    right.set_xlim(2010, last + (last - 2010) * 0.36)
    right.set_xticks(range(2010, last + 1, 2 if last < 2022 else 3))
    right.set_title(f"By type of college, 2010 = 100, through {last}", loc="left", fontsize=10.5)
    right.grid(axis="x", visible=False)
    finish(fig, "01_enrollment_by_sector.png", "Enrollment bottomed out in 2022; community colleges lost the most students",
           "US fall headcount at degree-granting colleges.",
           "Sources: NCES Digest table 303.25; IPEDS via Urban Institute where fetched; National Student Clearinghouse. "
           "2022-23 NCES totals may be rounded.\n2026 applies the Clearinghouse's preliminary +0.2% to its 2025 count.")


def chart_majors(enrol: pd.DataFrame, mind: pd.DataFrame) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.6))
    m = enrol[(enrol.topic == "major_shift") & (enrol.period == "2026") & enrol.value.notna()]
    names = {"Computer and information science: Undergraduate 4-year": "Computer science,\n4-year colleges",
             "Computer and information science: Undergraduate 2-year": "Computer science,\n2-year colleges",
             "Computer and information science: Graduate": "Computer science,\ngraduate",
             "Health: lowest change of any level": "Health, slowest-\ngrowing level",
             "Health: highest change of any level": "Health, fastest-\ngrowing level"}
    vals = [get(m, k, "yoy_pct", "2026") for k in names]
    bars(left, list(names.values()), vals, [ORANGE] * 3 + [AQUA] * 2)
    left.set_title("Change in enrollment, fall 2025 to fall 2026", loc="left", fontsize=10.5)
    groups = ["Men", "Women", "Associate", "Bachelor's"]
    y = np.arange(4)[::-1]
    for off, metric, color, label in ((0.2, "considered_changing_major", BLUE, "Thought about changing major*"),
                                      (-0.2, "changed_major", YELLOW, "Already changed major")):
        v = [get(mind, g, metric, "2025") for g in groups]
        right.barh(y + off, v, height=0.36, color=color, label=label)
        for yi, x in zip(y + off, v):
            right.text(x + 1, yi, f"{x:.0f}%", va="center")
    right.set_yticks(y, ["Men", "Women", "Associate\nstudents", "Bachelor's\nstudents"], color=INK)
    right.set_xlim(0, 72)
    right.set_xticks([])
    right.grid(False)
    right.spines["bottom"].set_visible(False)
    right.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.01), ncols=2, fontsize=9)
    right.set_title("Because of AI, October 2025", loc="left", fontsize=10.5)
    finish(fig, "02_ai_major_shifts.png", "Students are leaving computer science while health keeps growing",
           "Enrollment by field, and how many students say AI changed their plans.",
           "Sources: National Student Clearinghouse, preliminary fall 2026 (it does not say why majors changed); "
           "Lumina Foundation-Gallup, n = 3,801.\n* At least a fair amount of thought.")


def chart_international(intl: pd.DataFrame) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.6))
    years = ["2023/24", "2024/25", "2025/26"]
    money = [get(intl, "United States", "contribution", y) for y in years]
    jobs = [get(intl, "United States", "jobs_supported", y) for y in years]
    money.append(money[-1] + get(intl, "United States", "contribution_change", "2026/27"))
    jobs.append(jobs[-1] + get(intl, "United States", "jobs_change", "2026/27"))
    b = left.bar(years + ["2026/27\nestimate"], money, color=[BLUE] * 3 + ["#1757ac"], width=0.65)
    for bar, v, j in zip(b, money, jobs):
        left.text(bar.get_x() + bar.get_width() / 2, v + 0.8, f"${v:.1f}bn", ha="center", weight="bold")
        left.text(bar.get_x() + bar.get_width() / 2, v / 2, f"{j / 1000:.0f}k\njobs", ha="center", va="center", color="#ffffff")
    left.set_ylim(0, 50)
    left.set_yticks([])
    left.grid(False)
    left.spines["left"].set_visible(False)
    left.set_title("Spending and jobs supported", loc="left", fontsize=10.5)
    level = lambda e: 100 * (get(intl, e, "students", "2025/26") / get(intl, e, "students", "2024/25") - 1)
    vals = [get(intl, "New graduate students", "yoy_pct", "2025/26"), get(intl, "Master's", "yoy_pct", "2025/26"),
            level("Undergraduate"), get(intl, "Doctoral", "yoy_pct", "2025/26"), level("OPT"), level("All international")]
    bars(right, ["New graduate\nstudents", "Master's", "Undergraduate", "Doctoral", "Working after\nstudy (OPT)", "All international"],
         vals, [ORANGE if v < 0 else AQUA for v in vals])
    right.set_title("Change in students, 2024/25 to 2025/26", loc="left", fontsize=10.5)
    finish(fig, "03_international_impact.png", "International spending is falling, led by a collapse in master's students",
           "Economic contribution of international students, and enrollment by level.",
           "Sources: NAFSA (2026/27 is its estimate from a fall 2026 survey); IIE Open Doors 2026. The small fall in the total "
           "hides the drop\nbecause more past students are working on OPT.")


def chart_ai_use(use: pd.DataFrame) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 6), width_ratios=[1, 1.05])
    names = {"explain_concepts": "Explain a concept", "practice_quizzes": "Make practice quizzes",
             "summarize_readings": "Summarise readings", "draft_essays": "Draft essays",
             "answers_without_understanding": "Get answers without\nunderstanding them",
             "paste_with_little_editing": "Paste AI text in with\nlittle editing"}
    y = np.arange(len(names))[::-1]
    for off, who, color, label in ((0.2, "Self", BLUE, "I do this"), (-0.2, "Peers", YELLOW, "My peers do this")):
        v = [get(use, who, k, "2026") for k in names]
        left.barh(y + off, v, height=0.36, color=color, label=label)
        for yi, x in zip(y + off, v):
            left.text(x + 1, yi, f"{int(x + 0.5)}%", va="center")
    left.set_yticks(y, list(names.values()), color=INK)
    left.set_xlim(0, 72)
    left.set_xticks([])
    left.grid(False)
    left.spines["bottom"].set_visible(False)
    left.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.01), ncols=2, fontsize=9)
    left.set_title("What US college students use AI for, 2026", loc="left", fontsize=10.5)
    studies = [("14 experiments pooled, tested without AI", "2023-2026", "Learning, 14 experiments,\ntested without AI"),
               ("AI built by the instructor, 19 universities", "2025-2026", "Learning, instructor-built AI,\n19 universities"),
               ("Critical thinking, 26 studies pooled", "2026", "Critical thinking,\n26 studies")]
    y = np.arange(3)[::-1]
    for yi, (name, period, _) in zip(y, studies):
        mid, lo, hi = (get(use, name, m, period) for m in ("effect_sd", "effect_ci_low", "effect_ci_high"))
        if name.startswith("Critical"):
            wide = [get(use, name, m, period) for m in ("prediction_low", "prediction_high")]
            right.plot(wide, [yi, yi], color=MUTED, lw=1.5, ls=(0, (3, 3)))
            right.text(np.mean(wide), yi - 0.3, "dashed: where a new study could land", ha="center", fontsize=9, color=MUTED)
        right.plot([lo, hi], [yi, yi], color=AQUA, lw=4, solid_capstyle="round")
        right.plot(mid, yi, "o", color=INK, ms=9)
        right.text(mid, yi + 0.17, f"{mid:+.2f}", ha="center", weight="bold")
    right.axvline(0, color="#707070", lw=1)
    right.set_yticks(y, [s[2] for s in studies], color=INK)
    right.set_ylim(-0.6, 2.6)
    right.set_xlim(-0.75, 1.8)
    right.set_xlabel("Harms  <  effect in standard deviations  >  Helps")
    right.grid(axis="y", visible=False)
    right.set_title("Effect of AI on learning and thinking", loc="left", fontsize=10.5)
    drop = get(use, "Plain GPT-4", "later_exam_grade_change", "2025")
    finish(fig, "05_ai_use_and_thinking.png", "AI can help or harm thinking, depending on how it is used",
           "Average effects are positive, but they vary widely, and students suspect others of misusing it.",
           f"Not on the right-hand scale: a plain chatbot cut later exam grades by {-drop:.0f}% in a large maths trial (Bastani et al., PNAS 2025). Bars show 95% "
           "ranges.\nSources: Sacerdote and Parris-Bacon, NBER 36021, n = 1,003; arXiv 2607.08849 and 2611.19099 (preprints); Educational Psychology Review, 2026.")


def chart_students(intl: pd.DataFrame) -> None:
    fig, axes = plt.subplots(3, 1, figsize=(11, 9))
    groups = [("New international", 1e3, "{:.0f}k", "New international students each year, thousands"),
              ("All international", 1e6, "{:.2f}m", "All international students, millions"),
              ("All US higher education", 1e6, "{:.1f}m", "All students in US higher education, millions")]
    for ax, (name, scale, fmt, title) in zip(axes, groups):
        s = intl[(intl.entity == name) & (intl.metric == "students") & (intl.period >= "2015/16")].set_index("period")["value"].sort_index()
        ax.bar(s.index, s / scale, color=BLUE, width=0.72)
        for i, v in enumerate(s):
            ax.text(i, v / scale, fmt.format(v / scale), ha="center", va="bottom", fontsize=9)
        ax.set_ylim(0, s.max() / scale * 1.15)
        ax.set_yticks([])
        ax.grid(False)
        ax.spines["left"].set_visible(False)
        ax.set_title(title, loc="left", fontsize=10.5)
    new = lambda y: get(intl, "New international", "students", y)
    fall = 100 * (1 - new("2025/26") / new("2015/16"))
    finish(fig, "06_students_since_2015.png", f"The US now attracts {fall:.0f}% fewer new international students than in 2015",
           "Total numbers held up because more graduates stayed on to work, but fewer new students are arriving.",
           "Totals for 2020/21 to 2022/23 include students studying online from abroad.\nSource: IIE Open Doors, 2024 to 2026 editions.")


def chart_scenarios(sims: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.8))
    for ax, col, title, unit in ((axes[0], "tuition_loss", "Tuition revenue lost each year ($bn)", lambda v: f"${v:.0f}bn"),
                                 (axes[1], "jobs_lost", "Jobs no longer supported (thousands)", lambda v: f"{v:.0f}k")):
        for (name, g), color in zip(sims.groupby("scenario", sort=False), (AQUA, BLUE, ORANGE)):
            v = g[col] / (1000 if col == "jobs_lost" else 1)
            ax.plot(g.n, v, color=color, lw=2, marker="o", ms=4)
            ax.text(YEARS + 0.25, v.iloc[-1], f"{name.split()[0]}\n{unit(v.iloc[-1])}", va="center")
        ax.set_xlim(0.7, YEARS + 2.3)
        ax.set_ylim(0, None)
        ticks = [1, 4, 7, 10]
        ax.set_xticks(ticks, [sims[sims.n == t].year.iloc[0] for t in ticks])
        ax.set_title(title, loc="left", fontsize=10.5)
        ax.grid(axis="x", visible=False)
    end = sims[sims.n == YEARS].tuition_loss
    finish(fig, "04_contraction_scenarios.png", f"By 2035/36, colleges could lose ${end.min():.0f}bn to ${end.max():.0f}bn of tuition a year",
           "Three scenarios against 2025/26. These are what-if results, not forecasts.",
           "Baseline: only the fall in high-school graduates and the loss already estimated for 2026/27. Moderate and severe add yearly falls in "
           "international students\n(5% and 10% for five years) and in college-going (0.5% and 1%). Constant 2025/26 dollars. Jobs use NAFSA's average jobs per dollar.")


# ---------------------------------------------------------------- run
def report(d, heads, sims, a: Assumptions) -> str:
    e, i = d["enrol"], d["intl"]
    cs = compound(get(e, "Computer and information science: Undergraduate 4-year", "yoy_pct", "2025"),
                  get(e, "Computer and information science: Undergraduate 4-year", "yoy_pct", "2026"))
    states = i[(i.topic == "state") & (i.metric == "contribution") & (i.period == "2024/25")]
    share = 100 * states.value.sum() / get(i, "United States", "contribution", "2024/25")
    country = pd.DataFrame([[c, get(i, c, "students", "2024/25"), get(i, c, "students", "2025/26")] for c in ("India", "China")],
                           columns=["country", "2024/25", "2025/26"])
    country["change_pct"] = 100 * (country["2025/26"] / country["2024/25"] - 1)
    f = lambda x: "\n".join(f"- {k}: {v:,.1f}" for k, v in x.items())
    return "\n\n".join([
        "# Results", "Generated by `scripts/analysis.py`. Do not edit by hand.",
        "## Enrollment, first year to latest", peak_table(heads).round(1).to_markdown(floatfmt=",.1f"),
        f"## Majors\n\nComputer science at four-year colleges, fall 2024 to fall 2026: {cs:.1f}%",
        "## AI use and thinking", f(ai_use_summary(d["use"])),
        "## International students", country.round(1).to_markdown(index=False, floatfmt=",.1f"),
        f"Top five states' share of the 2024/25 contribution: {share:.0f}%",
        "### Cross-subsidy (uses assumptions)", f(cross_subsidy(d, a)), "### Talent pipeline (uses assumptions)", f(talent(d)),
        "## Scenarios", pd.Series(asdict(a), name="value").to_markdown(), scenario_table(sims).round(1).to_markdown(index=False, floatfmt=",.1f"),
        "### Year-10 tuition loss, moderate case, when one assumption changes ($bn)",
        sensitivity(d, a).round(2).to_markdown(index=False)]) + "\n"


def main() -> None:
    d = load()
    heads = headcount(d["enrol"])
    sims = pd.concat([simulate(d, s, ASSUMPTIONS) for s in SCENARIOS], ignore_index=True)
    style()
    chart_enrolment(d["enrol"], heads)
    chart_majors(d["enrol"], d["mind"])
    chart_international(d["intl"])
    chart_scenarios(sims)
    chart_ai_use(d["use"])
    chart_students(d["intl"])
    sims.round(3).to_csv(OUT / "scenarios.csv", index=False, lineterminator="\n")
    text = report(d, heads, sims, ASSUMPTIONS)
    (OUT / "results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
