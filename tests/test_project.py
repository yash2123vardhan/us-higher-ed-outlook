import json
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analysis as an
import fetch_data as fd
import update_live as ul


@pytest.fixture(scope="module")
def data():
    return an.load()


@pytest.mark.parametrize("name", list(fd.OUTPUTS))
def test_snapshots_are_valid(name):
    assert len(fd.load_snapshot(name))


def test_a_value_without_a_source_is_rejected(tmp_path, monkeypatch):
    df = pd.read_csv(fd.RAW / "snapshot_mindset.csv", dtype={"period": str})
    df.loc[0, "source_url"] = None
    df.to_csv(tmp_path / "x.csv", index=False)
    monkeypatch.setattr(fd, "RAW", tmp_path)
    with pytest.raises(ValueError, match="no source link"):
        fd.load_snapshot("x")


def test_api_pages_are_followed(monkeypatch):
    pages = {"a": {"results": [{"x": 1}], "next": "b"}, "b": {"results": [{"x": 2}], "next": None}}
    monkeypatch.setattr(fd, "get_json", lambda url: pages.get(url, pages["a"]))
    assert fd.pull("anything").x.tolist() == [1, 2]


def test_summary_counts_the_right_colleges():
    directory = pd.DataFrame({"unitid": [1, 2, 3, 4], "inst_control": [1, 1, 2, 1], "institution_level": [4, 2, 4, 4],
                              "degree_granting": [1, 1, 1, 0], "fips": [1, 2, 3, 4]})
    row = lambda u, level, race, n: dict(unitid=u, level=level, race=race, enrollment_fall=n)
    enrolled = pd.DataFrame([row(1, "Undergraduate", 99, 100), row(1, "Graduate", 99, 40), row(1, "Graduate", 8, 10),
                             row(2, "Undergraduate", 99, 50), row(3, "Undergraduate", 99, -2), row(4, "Undergraduate", 99, 999)])
    got = {(e, m): v for e, m, _, v in fd.summarise(enrolled, directory, 2020)}
    assert got[("All institutions", "fall_headcount")] == 190
    assert got[("Public 2-year", "fall_headcount")] == 50
    assert got[("Graduate", "nonresident_headcount")] == 10


def test_api_totals_must_match_nces():
    snap = fd.load_snapshot("snapshot_enrollment")
    live = pd.DataFrame([["All institutions", "fall_headcount", "2020", 25_000_000]], columns=["entity", "metric", "period", "value"])
    with pytest.raises(ValueError, match="do not match NCES"):
        fd.check_live(live, snap)


def test_growth_rates(data):
    t = an.peak_table(an.headcount(data["enrol"]))
    assert t.loc["Public 2-year", "peak_year"] == "2010"
    assert an.compound(-10, -10) == pytest.approx(-19)


def test_ai_use_summary(data):
    s = an.ai_use_summary(data["use"])
    assert s["rule_breaking_daily_vs_monthly_users_ratio"] == pytest.approx(26 / 7)
    assert s["paste_peers_minus_self_points"] == pytest.approx(41.7)


def test_fact_checks_point_to_current_records():
    checks = pd.read_csv(fd.ROOT / "data" / "fact_checks.csv")
    records = pd.concat([fd.load_snapshot(n) for n in fd.OUTPUTS]).set_index("record_id")
    assert checks.notna().all().all()
    assert set(checks.record) <= set(records.index)
    latest = checks.drop_duplicates("record", keep="last")
    assert (latest.source_link.to_numpy() == records.loc[latest.record, "source_url"].to_numpy()).all()


def test_no_change_means_no_loss(data):
    a = replace(an.ASSUMPTIONS, graduate_fall_by_2041=0)
    s = an.simulate(data, an.Scenario("flat", 0, 0), a)
    assert s.domestic_tuition_loss.abs().max() < 1e-9
    assert s.intl_spending_loss.iloc[-1] == pytest.approx(2.4)  # only the loss NAFSA already estimates


def test_scenarios_are_ordered(data):
    ends = [an.simulate(data, s, an.ASSUMPTIONS).tuition_loss.iloc[-1] for s in an.SCENARIOS]
    assert ends == sorted(ends) and ends[0] > 0


def test_class_index_reaches_the_wiche_projection():
    assert an.class_index(2025, an.ASSUMPTIONS) == 1
    assert an.class_index(2041, an.ASSUMPTIONS) == pytest.approx(0.87)


def test_live_students_cover_every_year_since_2015():
    s = ul.students()
    assert all(len(v) >= 11 and min(v) == "2015/16" for v in s.values())
    assert all(s["new_international"][y] < s["all_international"][y] < s["all_us"][y] for y in s["all_us"])


def test_bls_reply_is_read():
    row = lambda period, value: {"year": "2026", "period": period, "value": value}
    reply = {"status": "REQUEST_SUCCEEDED", "Results": {"series": [{"data": [row("M11", "2.9"), row("M10", "-"), row("M13", "2.8")]}]}}
    assert ul.parse_bls(json.dumps(reply).encode()) == {"2026-11": 2.9}
