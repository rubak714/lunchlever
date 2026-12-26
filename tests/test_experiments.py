from datetime import date
from pathlib import Path

import pytest

from lunchlever.experiments import Experiment, judge, read
from lunchlever.store import connect, insert, load

ROOT = Path(__file__).parent.parent
PLAN = Experiment("X", "n", "h", "s", "leads", "old", "new", date(2026, 10, 1), 200)


def world(leads_per_day: list[tuple[int, int]]):
    """One pair (old, new) of leads per day, with 50 euros for each ad on every day."""
    db = connect()
    ads, leads = [], []
    for number, pair in enumerate(leads_per_day, 1):
        day = f"2026-10-{number:02}"
        for ad, count in zip(("old", "new"), pair, strict=True):
            ads.append(
                {
                    "day": day,
                    "channel": "Meta",
                    "ad_id": ad,
                    "city": "Berlin",
                    "spend": 5_000,
                    "impressions": 1,
                    "clicks": 1,
                    "platform_leads": count,
                }
            )
            for _ in range(count):
                leads.append(
                    {
                        "created": day,
                        "email": f"p{len(leads)}@c.example",
                        "company": "C",
                        "city": "Berlin",
                        "people": 30,
                        "lang": "de",
                        "role": "hr",
                        "start": "now",
                        "consent": 1,
                        "ad_id": ad,
                        "tier": "B",
                        "meeting_on": "",
                    }
                )
    insert(db, "ads_daily", ads)
    insert(db, "leads", leads)
    return db


def test_no_verdict_before_the_budget_is_spent():
    result = judge(world([(0, 30)]), PLAN)
    assert (result["verdict"], result["p"]) == ("running", None)


def test_clearly_cheaper_is_scaled():
    assert judge(world([(2, 12), (3, 11)]), PLAN)["verdict"] == "scale"


def test_no_difference_is_killed():
    assert judge(world([(6, 7), (7, 6)]), PLAN)["verdict"] == "kill"


def test_a_lucky_week_after_the_end_does_not_count():
    result = judge(world([(6, 7), (7, 6), (0, 40)]), PLAN)
    assert result["variant"]["leads"] == 13
    assert (result["verdict"], result["last_day"]) == ("kill", "2026-10-02")


def test_the_sample_experiments_reach_the_right_verdict():
    db = connect()
    load(db, ROOT / "data" / "sample")
    verdicts = {p.id: judge(db, p)["verdict"] for p in read(ROOT / "experiments")}
    assert verdicts == {"EXP-01": "scale", "EXP-02": "kill", "EXP-03": "running"}


def test_plans_with_mistakes_are_refused():
    with pytest.raises(ValueError, match="metric"):
        Experiment("X", "n", "h", "s", "likes", "a", "b", date(2026, 10, 1), 1)
    with pytest.raises(ValueError, match="same ad"):
        Experiment("X", "n", "h", "s", "leads", "a", "a", date(2026, 10, 1), 1)


def test_an_old_report_does_not_know_the_future():
    db = world([(2, 12), (3, 11)])
    assert judge(db, PLAN, today=date(2026, 10, 1))["verdict"] == "running"
