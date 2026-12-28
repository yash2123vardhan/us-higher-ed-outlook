# Where US higher education is heading

[![Tests](https://github.com/yash2123vardhan/us-higher-ed-outlook/actions/workflows/tests.yml/badge.svg)](https://github.com/yash2123vardhan/us-higher-ed-outlook/actions/workflows/tests.yml)

AI, demographics and falling international enrollment: sourced data, a live IPEDS feed and a 10-year scenario model.
Data to December 2026.

## Live report

![Live report: new international students each year and monthly unemployment](output/live_report.png)

This picture is redrawn from the newest data by a daily GitHub job. Student numbers change each November and unemployment changes monthly.

**Power BI version:** download the repository and open [`powerbi/HigherEdOutlook.pbip`](powerbi/HigherEdOutlook.pbip) in Power BI Desktop.
It reads this repository online, so **Refresh** loads the newest figures. [How to open it and publish it](powerbi/README.md).

**Interactive version:** [open it on Yash's portfolio](https://yash2123vardhan.notion.site/portfolio) to filter years, hide series and see every
value. The file is [`docs/report.html`](docs/report.html). A simpler page is in [`docs/index.html`](docs/index.html).

![Enrollment since 2010, in total and by type of college](output/01_enrollment_by_sector.png)

## What did I find?

**In one sentence:** the headline fall in international students hides a much larger one, and the evidence that AI has already hurt
graduates' job prospects is weak.

**Worked out in this project**

| Finding | Result | How sure? |
|---|---|---|
| The headline hides the fall in international students | The total fell 2.7% in 2025/26. **Without graduates who stayed on to work (OPT), it fell 8.3%** | Solid: arithmetic on official counts |
| Total US enrollment turned a corner after 2022 | From -1.0% a year to **+2.9% a year** | Passes the test (adjusted p = 0.044), but on only two years of recovery |
| Graduate unemployment since ChatGPT | +0.25 points more than overall unemployment explains, but only **+0.09 when compared with 2018-2019** | Weak: it depends on the comparison years |
| Tuition at risk by 2035/36 | **$8bn to $31bn a year** | What-if scenarios, not a forecast |

**Found by others and brought together here:** AI tools built to teach can raise learning, while a plain chatbot cut later exam grades by
17% in one large trial.

**What this does not show:** that AI caused students to change major, or that it caused any change in graduate jobs. These tests
only ask whether a pattern is larger than chance.

## Key findings

1. **Enrollment is not falling overall today.** It fell about 11% from 2010 to 2022, then recovered to 19.8 million in fall 2024 (official count). The National Student
   Clearinghouse counted 19.4 million students in fall 2025 (+1.0%), and fall 2026 is about flat (+0.2%, preliminary).
2. **The sharp fall is in international master's students,** down 22% in 2025/26. The headline total fell only 2.7%, because
   more graduates stayed on to work (OPT, +14%).
3. **That has a price.** International students' contribution fell from $43.8bn in 2023/24 to $39.9bn in 2025/26, with 69,000
   fewer jobs supported. NAFSA estimates another $2.4bn loss for 2026/27.
4. **Students are acting on AI.** 16% say they have already changed major because of it. Computer science enrollment at
   four-year colleges is down about 19% in two years, while health grew 2% to 6% in fall 2026.
5. **AI can help or harm thinking.** 57% of college students use it weekly. Experiments show small average gains, but a plain chatbot
   cut later exam grades 17% in one large trial, while tools designed to teach did not.
6. **The next ten years could cost colleges $8bn to $31bn of tuition a year by 2035/36,** depending on the scenario. These are
   what-if results built on stated assumptions, not forecasts.

## 1. How students are responding to AI

![Change in majors, and students reconsidering because of AI](output/02_ai_major_shifts.png)

| Because of AI (October 2025) | Gave changing major at least a fair amount of thought | Already changed |
|---|---:|---:|
| All students | 47% | 16% |
| Associate / bachelor's | 56% / 42% | 19% / 13% |
| Men / women | 60% / 38% | 21% / 12% |

Source: [Lumina-Gallup](https://news.gallup.com/poll/704087/college-students-weigh-impact-majors-careers.aspx), 3,801 US students, self-reported. They came from an online panel, not a random sample,
so the results are weighted but may not match all students. About seven in ten technology and vocational students had thought about changing.

**Does the worry match reality?**

| Students feel | Evidence | Reading |
|---|---|---|
| 61% of the Class of 2026 were pessimistic about their career | 42.5% of recent graduates are underemployed; unemployment is 5.2% | **Partly justified** |
| 24% think AI will create jobs | More than 50% of hiring managers think so | **Gloomier than employers** |
| Computer science is a risk | 7.0% unemployment for recent graduates (2024 data) | **Justified in the short run** |
| AI will replace entry-level work | 1% of employers are considering it, down from 11%; 35% of entry-level postings ask for AI skills | **Overstated so far** |

Leaving computer science may prove costly if demand for AI skills keeps rising. The Clearinghouse does not say why
students left, so AI is a likely cause rather than a proven one. No survey was found that splits these answers by domestic
and international applicants, or covers high-school students.

## 2. How students use AI, and what it does to their thinking

![What students use AI for, and its measured effect](output/05_ai_use_and_thinking.png)

**Use today**

- 57% of college students use AI for coursework at least weekly and about 20% daily. 13% never do (Lumina-Gallup, October 2025).
- Among students from middle school to college, homework use rose from 48% to 62% between May and December 2025.
  **Younger students drove this rise.** RAND says college use "remained relatively steady" but gives no college figure
  ([source](https://www.rand.org/news/press/2026/03/student-use-of-ai-for-homework-rises-as-concerns-grow.html)).

**Assignments**

| Measure | Figure | Read it with care |
|---|---:|---|
| Used AI to complete assignments / write a full essay | 25% / 19% | Self-reported, July 2025, 1,047 students ([source](https://www.insidehighered.com/news/students/academics/2025/08/29/survey-college-students-views-ai)) |
| Paste AI text in with little editing: "I do" / "my peers do" | 8% / 50% | The truth is probably in between. 1,003 students, working paper ([source](https://ai.dartmouth.edu/sites/ai/files/2026-10/AIs%20Impacts%20in%20Higher%20Education%20Sacerdote%2010.29.26.pdf)) |
| Submitted AI work knowing it may break rules | At least 9% of AI users | 95,513 students, but from spring 2024 ([source](https://www.universityofcalifornia.edu/news/largest-study-ai-use-undergrads-revealing-disparities-access-and-cheating)) |
| The same, among daily / monthly AI users | 26% / 7% | A link, not proof that use causes cheating |
| Papers that are over 80% AI text | 3.3% in 2023, 14.8% in 2025-26 | Turnitin sells the detector, and detectors make mistakes |
| The same, US colleges only | 19.4% (UK 9.8%, Australia 10.2%) | 33 million US submissions, October 2025 to April 2026. Same detector, so the same doubts ([source](https://www.aap.com.au/aapreleases/cision20260707ae98988/)) |

**Exams**

- 46% of students use AI to study for tests. No reliable national figure was found for AI use *during* exams, so that gap is left open.
- Colleges are moving back to paper. Exam-booklet sales at UC Berkeley's store rose 80% over two years
  ([Wall Street Journal, quoted by Gizmodo](https://gizmodo.com/ai-cheating-is-so-out-of-hand-in-americas-schools-that-the-blue-books-are-coming-back-2000607771)), and Princeton began supervising
  in-person exams in July 2026 after 133 years without doing so ([source](https://www.universityherald.com/articles/80380/20260623/princeton-university-now-requires-supervised-person-exams-amid-ai-cheating-concerns.htm)).
- In one Brown University economics course, the take-home midterm averaged 96% and the supervised final 48.6%
  ([source](https://www.insidehighered.com/news/faculty/learning-assessment/2026/07/08/brown-professor-suspects-most-his-class-used-ai-cheat)). Past midterms averaged 65% to 80%, and past
  finals never averaged below 65%. This is a single course: 18 students dropped it and 9 more skipped the final. A
  [later analysis](https://arxiv.org/pdf/2607.27978) (preprint) says the scores cannot show how many students used AI, or which ones.

**Does AI use weaken thinking?** The best evidence says **it depends on how it is used**.

| Study | Finding | Strength |
|---|---|---|
| 14 randomised experiments, students tested without AI | Small gain in learning (+0.19 SD) | Strong design, preprint |
| 7,200 students at 19 universities, mostly US | AI built by the instructor raised AI-free exam results (+0.32 SD) | Strong design, preprint |
| High-school maths, PNAS 2025 | Plain chatbot: practice up 48%, later exam **down 17%**. A tutor version with safeguards largely avoided the harm | Strong design, Turkey |
| 26 studies of critical thinking | Positive on average (+0.54), but a new study could show harm or large gains | Very mixed results |
| [MIT brain-scan study](https://arxiv.org/abs/2506.08872) | Weaker brain connectivity while writing with ChatGPT | 54 people, only 18 in the last session, preprint, methods disputed |
| [Survey of 666 people in the UK](https://www.mdpi.com/2075-4698/15/1/6) | Heavier AI users scored lower on critical thinking | **Do not rely on it for now.** The journal is investigating the accuracy of its data ([notice, 21 December 2026](https://www.mdpi.com/2075-4698/16/12/475)). Correlation only |

- **The pattern:** asking AI for *answers* tends to replace thinking. Asking for *hints, feedback or practice* tends to support it.
- **Students are worried.** In the same RAND survey (ages 12 to 29, not only college), 67% agree that more AI schoolwork harms critical thinking, up from 54% earlier in 2025. Non-users are more
  worried (78%) than users (60%).
- **Positive averages may be inflated.** A December 2026 review found that correcting for unpublished results cut one estimate from
  0.84 to 0.08.
- **What is not known:** no study here shows that AI lowers intelligence or causes lasting damage. Most run for days or months, not years.

**Why it matters for the forecast.** If degrees certify work that AI did, employers may trust them less. That risk is not in the
scenario model, because no study found puts a number on it.

## 3. Live data and snapshots

```mermaid
flowchart LR
  A[Urban Institute API<br>IPEDS, annual] -->|live| F[fetch_data.py]
  B[Released reports<br>NSC, IIE, NAFSA, Gallup] -->|entered by hand| R[data/raw]
  R -->|validated| F
  F --> P[data/processed]
  P --> S[analysis.py] --> O[charts, scenarios, results]
```

**Two sources here have an open API.** "Live" means fetched when you run the script. It does not mean real time: IPEDS is
annual and runs one to three years behind, and unemployment is monthly.

| Source | Provides | Updated | Access |
|---|---|---|---|
| Urban Institute Education Data Portal (IPEDS) | Enrollment by college, level and residency | Annually | **Live API**, free, no key |
| Bureau of Labor Statistics | Unemployment, graduates and all workers | Monthly | **Live API**, free, no key |
| NCES Digest | Official enrollment by sector | Annually | Snapshot |
| National Student Clearinghouse | Newest enrollment and majors | October, January, May | Snapshot |
| IIE Open Doors | International students by level and country | November | Snapshot |
| NAFSA | International spending and jobs | November | Snapshot |
| Lumina-Gallup, Handshake, RAND | Student views and AI use | Yearly or irregular | Snapshot |
| WICHE | High-school graduate projections | About every four years | Snapshot |

- API totals are checked against the official NCES table. If too many differ by more than 3%, the pull is rejected.
- The last pull covered 2010 to 2024, and every total was within 1.6% of the NCES table. The feed fills the years that table lacks.
- If the API fails, the last good pull is used and a warning is printed.
- Every processed row says `live_api` or `snapshot` in its `access` column.
- A free GitHub Action refreshes IPEDS monthly, and another checks the live page daily. The daily run also adds one row to [`data/daily_log.csv`](data/daily_log.csv), so releases and revisions can be traced. Next releases are listed in [`data/raw/sources.csv`](data/raw/sources.csv).

## 4. Who is losing students

**By type of college, 2010 to 2024** (2024 comes from the live IPEDS feed)

| Type | Fall 2010 | Fall 2024 | Change |
|---|---:|---:|---:|
| Public 4-year | 7.92m | 9.85m | +24% |
| Public 2-year | 7.22m | 4.48m | -38% |
| Private nonprofit 4-year | 3.82m | 4.30m | +12% |
| Private for-profit | 2.02m | 1.10m | -46% |

Some community colleges began offering bachelor's degrees and were reclassified as four-year, which exaggerates both public trends.

**Latest changes**

| Group | Fall 2025 | Fall 2026 (preliminary) |
|---|---:|---:|
| Undergraduate | +1.2% | +0.6% |
| Graduate | -0.3% | -1.6% |
| Master's / doctoral | not located | -3.7% / -0.5% |
| Community college undergraduates | +3.0% | +1.2% |
| Private nonprofit 4-year undergraduates | -1.6% | 0.0% |

**A widening gap.** Harvard admitted 3.7% of applicants for fall 2026, Princeton 4.1% and Columbia 4.2%. Meanwhile at least 16
nonprofit colleges announced closures in 2025, and one tracker already listed 15 for 2026 by September.

**International students by country**

| Country | 2024/25 | 2025/26 | Change |
|---|---:|---:|---:|
| India | 363,019 | 339,435 | -6.5% |
| China | 265,919 | 254,458 | -4.3% |
| South Korea | 42,293 | 40,874 | -3.4% |
| Canada | 29,903 | 31,125 | +4.1% |
| Nepal | 24,890 | 29,058 | +16.7% |
| Vietnam | 25,584 | 27,257 | +6.5% |
| Bangladesh | 20,156 | 22,534 | +11.8% |

India's total hides the real shift: graduate students fell 34% while those working on OPT rose 27%. For fall 2026, colleges in
an early survey report international enrollment down 9% and new students down 15%.

## 5. Students coming to the US since 2015

![New international, all international and all US students by year](output/06_students_since_2015.png)

| School year | New international | Change | All international | All US students | International share |
|---|---:|---:|---:|---:|---:|
| 2015/16 | 300,743 |  | 1,043,839 | 20.3m | 5.2% |
| 2016/17 | 290,836 | -3.3% | 1,078,822 | 20.2m | 5.3% |
| 2017/18 | 271,738 | -6.6% | 1,094,792 | 19.8m | 5.5% |
| 2018/19 | 269,383 | -0.9% | 1,095,299 | 19.8m | 5.5% |
| 2019/20 | 267,712 | -0.6% | 1,075,496 | 19.7m | 5.5% |
| 2020/21 | 145,528 | -45.6% | 914,095 | 19.7m | 4.6% |
| 2021/22 | 261,961 | +80.0% | 948,519 | 20.3m | 4.7% |
| 2022/23 | 298,523 | +14.0% | 1,057,188 | 19.0m | 5.6% |
| 2023/24 | 298,705 | +0.1% | 1,126,690 | 18.9m | 5.9% |
| 2024/25 | 277,118 | -7.2% | 1,177,766 | 19.2m | 6.1% |
| 2025/26 | 228,123 | -17.7% | 1,146,163 | 19.0m | 6.0% |

- **New arrivals are 24% below 2015/16,** and lower than in any year since except pandemic-hit 2020/21.
- **The total hides this.** It is 10% higher than in 2015/16 because more graduates stay on to work (OPT).
- **A monthly signal agrees.** Active student-visa records were 1.19 million in October 2026, down 7.1% in a year. These count records,
  not enrollments.
- These US totals come from Open Doors and differ slightly from the NCES count in section 4. Totals for 2020/21 to 2022/23 include
  students studying online from abroad.

## 6. What international students contribute

![Contribution, jobs and change by level](output/03_international_impact.png)

| State | Contribution, 2024/25 | NAFSA's estimated loss, 2026/27 |
|---|---:|---:|
| California | $6.3bn | $352m |
| New York | $5.9bn | $334m |
| Massachusetts | $3.6bn | $196m |
| Texas | $2.5bn | $137m |
| Illinois | $2.4bn | $137m |

These five states hold 48% of the total. NAFSA's dollar figure covers tuition and living costs, less US funding. Its job count
includes jobs created directly and indirectly.

**Do they subsidise American students?** The evidence says they help.

- They paid 12% of public universities' net tuition in 2016, and over 30% at some ([Chen](https://edworkingpapers.com/sites/default/files/Chen_EdExports_EdWorkingPaper%20v3.pdf)).
- When states cut funding 10%, public research universities raised foreign enrollment 16%
  ([Bound et al., 2020](https://www.econgaurav.com/papers/Passage_to_America.pdf)). They were filling a budget gap.
- Shih (2017) finds international graduate students help fund places for domestic ones, as cited by Chen.
- **Estimate `[EST]`:** at the assumptions below, replacing one international student's tuition takes about 2.7 domestic
  students. The yearly tuition gap since the 2023/24 peak is about $3.5bn.

Doctoral students are the exception: many are funded by the university, so they bring research output more than tuition.

## 7. What could happen next

![Tuition and job losses in three scenarios](output/04_contraction_scenarios.png)

| Scenario | International students | College-going | Tuition lost in 2030/31 | in 2035/36 | Jobs in 2035/36 |
|---|---|---|---:|---:|---:|
| Baseline | No change after 2026/27 | No change | $4bn | $8bn | 74,000 |
| Moderate | -5% a year for five years | -0.5% a year | $12bn | $20bn | 197,000 |
| Severe | -10% a year for five years | -1% a year | $19bn | $31bn | 305,000 |

All three include the projected 13% fall in high-school graduates by 2041 (WICHE) and NAFSA's loss for 2026/27.

**The model.** High-school class size relative to 2025 is $h_y = 1 - 0.13(y-2025)/16$. Domestic undergraduates in year $n$ are

$$S_n = S_0(1+p)^n\left[\tau\bar{h}_n + (1-\tau)\right]$$

where $\bar{h}_n$ averages the last four classes, $p$ is the yearly change in college-going and $\tau$ is the share of students who
follow high-school classes. With international spending $C_n$, its tuition share $\theta$ and net tuition $T$ per domestic student:

$$\text{Tuition loss}_n = \theta(C_0 - C_n) + T(S_0 - S_n)$$

$$\text{Jobs lost}_n = \left[(C_0 - C_n) + T(S_0 - S_n)\right] \times \frac{309409}{39.9\text{ billion}}$$

| Assumption `[EST]` | Value | Range tested | Effect on moderate 2035/36 loss |
|---|---:|---:|---:|
| Net tuition per domestic undergraduate, $T$ | $10,000 | $7,000-13,000 | $16bn-25bn |
| Share tracking high-school classes, $\tau$ | 65% | 50-80% | $19bn-22bn |
| Tuition share of international spending, $\theta$ | 55% | 45-65% | $19bn-22bn |

**Wider effects**

- **Talent.** International students earned 55% of US computer science PhDs in 2025, and 73% of STEM doctorates on temporary visas
  were still in the US five years later. Doctoral enrollment rose 3%, so the research pipeline has not shrunk yet. The risk is in
  master's students: about 67,000 fewer in one year, of whom some 15,000 to 27,000 might have become STEM workers `[EST]`.
- **College towns.** Losses land where colleges are the main employer. This project has no town-level data, so it does not rank them.
- **Closures.** A [Federal Reserve study](https://federalreserve.gov/econres/feds/files/2025003pap.pdf) models up to 80 extra closures a year if enrollment fell 15% at once. That is its
  worst case, not a forecast, and it is not part of this project's model.
- **Wages.** Fewer graduates could raise the pay premium for a degree, while AI could lower it for entry-level work. This project does not
  estimate the net effect.

## 8. Do the trends hold up?

Ten patterns were tested against normal variation. P-values are adjusted for testing ten claims at once.

| Claim | Size | Adjusted p | Result |
|---|---:|---:|---|
| Total enrollment changed direction after 2022 | -1.0% a year before, +2.9% after | 0.044 | **Supported** |
| Public four-year colleges outgrew two-year colleges | +4.9 points a year | < 0.001 | **Supported** |
| Students say peers paste AI text far more than they do | +41.7 points | < 0.001 | **Supported** |
| Students say peers draft essays with AI far more than they do | +31.5 points | < 0.001 | **Supported** |
| Non-users worry more than users that AI harms critical thinking | +18 points | < 0.001 | **Supported** |
| Men changed major because of AI more than women | +9 points | < 0.001 | **Supported** |
| Graduate unemployment is higher after ChatGPT than overall unemployment explains | +0.25 points | 0.040 | **Weak** |
| The 2025/26 fall in new international students is unusual | -17.7% | 0.195 | **Not shown** |
| International graduate enrollment outgrew undergraduate, 2010-2024 | +2.8 points a year | 0.223 | **Not shown** |
| Unemployment at ages 20 to 24 is higher than overall unemployment explains | +0.25 points | 0.223 | **Not shown** |

- **"Supported" does not mean AI caused it.** These tests only ask whether a pattern is too large to be chance.
- **"Weak" graduate result:** it shrinks to +0.09 points (p = 0.10) when the comparison starts in 2018 instead of 2015.
- **"Not shown" does not mean false.** The fall in new international students is a real count. Seven normal years are too few to prove that
  a fall this size is rare.
- **Cannot be tested with this data:** that AI caused the fall in computer science, that AI use causes cheating, that homework use truly rose
  from 48% to 62%, and that AI weakens thinking in the long run.

Methods and limits for every test are in [`output/trend_tests.csv`](output/trend_tests.csv) and [`scripts/trend_tests.py`](scripts/trend_tests.py).

## Run it

```bash
git clone https://github.com/yash2123vardhan/us-higher-ed-outlook.git
cd us-higher-ed-outlook
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/fetch_data.py            # live API plus snapshots
python scripts/fetch_data.py --offline  # no internet needed
python scripts/analysis.py              # results and charts in output/
python scripts/update_live.py           # data for the live page
python scripts/live_report.py           # picture at the top of this page
python scripts/trend_tests.py           # tests of the main trends
python scripts/build_report.py          # interactive report
python -m pytest                        # tests
```

To add a new report, put its figures in the matching `data/raw/snapshot_*.csv` file with a source, date and link. Validation
rejects any value without one.

```text
data/raw/         snapshots, source list, last API pull
data/fact_checks.csv  figures compared with their original source, and the result
data/processed/   the four datasets used by the analysis
scripts/          fetch_data.py, analysis.py, update_live.py
output/           charts, scenarios.csv, results.md
docs/             live page and its data
powerbi/          Power BI project that reads this repository online
tests/            data and model checks
```

| Label | Meaning |
|---|---|
| `REPORTED` / `DERIVED` | Published figure / arithmetic on published figures |
| `[EST]` | An estimate, by the source or this project |
| `NOT_FOUND` | No reliable published figure was found, so the value is left blank rather than guessed |
| `UNCONFIRMED` | Published, but not checked against the original |
| `primary` / `secondary` | From the organisation itself / through another publication |

## Limitations

- **Two enrollment counts are used.** NCES and the Clearinghouse use different methods, so they are drawn as separate lines and never joined.
- **Fall 2026 is preliminary,** based on 46% of institutions. The final Clearinghouse report is due in January 2027.
- **The scenarios are simple.** They leave out price changes, state funding, adult learners, new programs and any AI effect on
  demand. The fall in high-school graduates is spread evenly, although WICHE's path is not even.
- **Job losses are rough.** They apply NAFSA's average jobs per dollar to all lost revenue, including domestic tuition. NAFSA's own
  2026/27 estimate implies more jobs per dollar lost, so near-term losses may be higher.
- **A domestic student who skips college still works and spends,** so domestic job losses are losses to colleges, not to the whole economy.
- **AI-use surveys are self-reported,** and students may under-report what is not allowed.
- **Possible conflict:** this project was built with Claude, an AI system made by Anthropic, and it covers the effects of AI.
- **Many figures are second-hand.** Check rows marked `secondary` before citing them.
  [`data/fact_checks.csv`](data/fact_checks.csv) lists the figures already compared with their original source.

This is research, not financial or policy advice.
