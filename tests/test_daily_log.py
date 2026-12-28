"""The daily log: one row per day, never two."""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import daily_log as dl


def test_one_row_per_day(tmp_path):
    live = json.loads(dl.LIVE.read_text(encoding="utf-8"))
    log = tmp_path / "log.csv"
    day = lambda d: dl.row(live, datetime(2027, 1, d, 9, tzinfo=ZoneInfo("America/Chicago")))
    assert dl.add(log, day(1)) and dl.add(log, day(2))
    assert not dl.add(log, day(2))
    lines = log.read_text().splitlines()
    assert len(lines) == 3 and lines[1].startswith("2027-01-01,") and lines[2].startswith("2027-01-02,")
