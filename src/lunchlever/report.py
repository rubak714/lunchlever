"""The weekly report: what the money bought, what is off, and what to decide."""

from calendar import monthrange
from datetime import date, timedelta
from sqlite3 import Connection

from .experiments import Experiment, judge
from .store import query

CITY_WEEKS = 4


def last_full_week(db: Connection) -> date:
    """The Monday of the newest week that has a Sunday in the ad data."""
    newest = date.fromisoformat(db.execute("SELECT MAX(day) FROM ads_daily").fetchone()[0])
    sunday = newest - timedelta(days=(newest.weekday() + 1) % 7)
    return sunday - timedelta(days=6)


def build(db: Connection, plans: list[Experiment], monday: date) -> dict:
    sunday = monday + timedelta(days=6)
    before = monday - timedelta(days=7)
    week = {"monday": monday.isoformat(), "sunday": sunday.isoformat()}
    last = {"monday": before.isoformat(), "sunday": (sunday - timedelta(days=7)).isoformat()}
    pace = query(db, "pace", sunday=week["sunday"])
    for row in pace:
        row["expected"] = row["planned"] * sunday.day // monthrange(sunday.year, sunday.month)[1]
    first = (monday - timedelta(weeks=CITY_WEEKS - 1)).isoformat()
    return {
        **week,
        "channels": query(db, "channels", **week),
        "channels_before": query(db, "channels", **last),
        "cities": query(db, "cities", first=first, sunday=week["sunday"]),
        "pace": pace,
        "trend": query(db, "trend", sunday=week["sunday"]),
        "missing_days": query(db, "missing_days", **week),
        "quality": query(db, "lead_quality", **week)[0],
        "experiments": [judge(db, p, sunday) for p in plans if p.start <= sunday],
    }
