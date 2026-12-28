import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_report as br
import trend_tests as tt


def test_exact_tests_on_known_cases():
    assert tt.sign_flip_p(np.array([1.0, 2.0, 3.0])) == pytest.approx(2 / 8)
    assert tt.permutation_p(np.array([0.0, 0.0, 0.0, 5.0]), 1) == pytest.approx(1 / 4)


def test_shift_ignores_a_rise_that_overall_unemployment_explains():
    months = [f"{y}-{m:02d}" for y in range(2015, 2027) for m in range(1, 13)]
    rng = np.random.default_rng(0)
    overall = 4 + rng.normal(0, 0.5, len(months))
    late = np.array([m >= "2022-12" for m in months])
    h = pd.DataFrame({"everyone_16_and_over": overall, "same": 0.5 * overall + rng.normal(0, 0.05, len(months))}, index=months)
    h["higher"] = h.same + 0.4 * late
    assert abs(tt.shift(h, "same")[0]) < 0.05
    assert tt.shift(h, "higher")[0] == pytest.approx(0.4, abs=0.05)


def test_readme_results_match_the_tests():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    counts = tt.run().result.value_counts()
    section = readme.split("## 8. Do the trends hold up?")[1].split("## Run it")[0]
    for result in ("Supported", "Weak", "Not shown"):
        assert section.count(f"| **{result}** |") == counts.get(result, 0)


def test_report_data_is_complete():
    d = br.data()
    json.dumps(d, allow_nan=False)
    assert all(len(v) == len(d["months"]) for v in d["unemployment"].values())
    assert all(sum(v.values()) == d["total"][y] for y, v in d["split"].items())
    assert "__DATA__" not in (ROOT / "docs" / "report.html").read_text(encoding="utf-8")
