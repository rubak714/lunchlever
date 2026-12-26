from datetime import date
from pathlib import Path

import pytest

from lunchlever import report
from lunchlever.experiments import read
from lunchlever.store import connect, load

ROOT = Path(__file__).parent.parent
MONDAY = date(2026, 12, 14)


@pytest.fixture(scope="module")
def db():
    db = connect()
    load(db, ROOT / "data" / "sample")
    return db


@pytest.fixture(scope="module")
def week(db):
    return report.build(db, read(ROOT / "experiments"), MONDAY)


def test_the_newest_full_week(db):
    assert report.last_full_week(db) == MONDAY


def test_the_missing_day_is_found(week):
    assert week["missing_days"] == [{"day": "2026-12-16", "channel": "Meta"}]


def test_no_day_is_missing_in_a_complete_week(db):
    assert report.build(db, [], date(2026, 12, 7))["missing_days"] == []


def test_channels_add_up_to_the_people_of_the_week(week):
    matched = sum(c["leads"] for c in week["channels"])
    assert matched + week["quality"]["no_ad"] == week["quality"]["people"]


def test_spend_is_the_same_in_every_table(db, week):
    total = db.execute("SELECT SUM(spend) FROM ads_daily").fetchone()[0]
    assert sum(row["spend"] for row in week["trend"]) == total
    this_week = sum(r["spend"] for r in week["trend"] if r["week"] == MONDAY.isoformat())
    assert this_week == sum(c["spend"] for c in week["channels"])


def test_plan_is_split_by_days(week):
    linkedin = week["pace"][0]
    assert linkedin["expected"] == 780_000 * 20 // 31
