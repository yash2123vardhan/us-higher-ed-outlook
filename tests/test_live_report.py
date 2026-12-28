import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import live_report as lr

POWERBI = ROOT / "powerbi"


def test_headline_uses_the_newest_periods():
    live = {"students": {"new_international": {"2015/16": 200, "2016/17": 150}},
            "unemployment": {"graduates": {"2026-10": 2.6, "2026-11": 2.4}}}
    assert lr.headline(live) == [("150", "new international students, 2016/17"), ("-25%", "change since 2015/16"),
                                 ("2.4%", "graduate unemployment, November 2026")]


def test_power_bi_finds_the_data_it_reads():
    model = "".join(p.read_text() for p in POWERBI.rglob("*.tmdl"))
    for path in re.findall(r'RelativePath = "([^"]+)"', model):
        assert (ROOT / path).exists()
    live = json.loads((ROOT / "docs" / "live.json").read_text())
    assert {"graduates", "everyone"} <= set(live["unemployment"])
    assert {"new_international", "all_international", "all_us"} <= set(live["students"])
    use = pd.read_csv(ROOT / "data" / "processed" / "ai_use_and_learning.csv")
    tasks = re.findall(r'(\w+) = "', re.search(r"Labels = \[(.*?)\]", model).group(1))
    assert len(tasks) == 6
    assert set(tasks) <= set(use[use.entity == "Self"].metric) & set(use[use.entity == "Peers"].metric)


def test_power_bi_visuals_use_fields_that_exist():
    fields = set()
    for p in POWERBI.rglob("tables/*.tmdl"):
        fields |= {(p.stem, a or b) for a, b in re.findall(r"^\t(?:column|measure) (?:'([^']+)'|(\w+))", p.read_text(), re.M)}
    used = set()
    for p in POWERBI.rglob("visual.json"):
        for role in json.loads(p.read_text())["visual"]["query"]["queryState"].values():
            for item in role["projections"]:
                field = next(iter(item["field"].values()))
                used.add((field["Expression"]["SourceRef"]["Entity"], field["Property"]))
    assert used and used <= fields


def test_unemployment_history_reply_is_read():
    import fetch_unemployment as fu
    series = [{"seriesID": s, "data": [{"year": "2026", "period": "M11", "value": v}]} for s, v in (("LNS14027662", "2.4"), ("LNS14000036", "8.1"))]
    reply = {"status": "REQUEST_SUCCEEDED", "Results": {"series": series}}
    assert fu.parse_many(json.dumps(reply).encode()) == {"graduates_25_and_over": {"2026-11": 2.4}, "ages_20_to_24": {"2026-11": 8.1}}
