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


def alerts(week: dict) -> list[str]:
    """What a person has to look at before trusting or spending more."""
    found = []
    for row in week["missing_days"]:
        found.append(
            f"The export has no {row['channel']} rows for {row['day']}. Its leads are counted and "
            "its spend is not, so the week looks cheaper than it was."
        )
    for row in week["pace"]:
        gap = row["spent"] / row["expected"] - 1
        if abs(gap) > 0.05:
            found.append(
                f"{row['channel']} is {abs(gap):.0%} {'over' if gap > 0 else 'under'} its plan "
                f"for this point of the month."
            )
    for now in week["channels"]:
        if now["claimed"] > now["leads"] * 1.05:
            found.append(
                f"{now['channel']} claims {now['claimed']} leads, the lead list has "
                f"{now['leads']}. I count the list."
            )
    if week["quality"]["no_ad"]:
        found.append(f"Without an ad tag this week: {week['quality']['no_ad']}.")
    return found


def price(spend: int, results: int) -> str:
    return f"€{spend / results / 100:,.0f}" if results else "none yet"


def verdict(result: dict) -> str:
    """One sentence for one experiment."""
    plan, control, variant = result["plan"], result["control"], result["variant"]
    unit = {"leads": "lead", "qualified": "qualified lead", "meetings": "meeting"}[plan.metric]
    prices = (
        f"{price(variant['spend'], variant[plan.metric])} against "
        f"{price(control['spend'], control[plan.metric])} per {unit}"
    )
    if result["verdict"] == "running":
        spent = result["spent"] / plan.budget / 100
        return f"RUNNING. {spent:.0%} of the budget is spent, so there is no verdict yet."
    if result["verdict"] == "scale":
        return f"SCALE. {prices}. Luck alone would do this in {result['p']:.1%} of cases."
    return f"KILL. {prices}, and luck alone would do this in {result['p']:.0%} of cases."


def markdown(week: dict) -> str:
    """Short enough for a chat message."""
    before = {c["channel"]: c for c in week["channels_before"]}
    lines = [f"# Week of {week['monday']}", "", "## Look at this first", ""]
    lines += [f"- {a}" for a in alerts(week)] or ["- Nothing unusual."]
    lines += ["", "## Channels", ""]
    lines += ["| Channel | Spend | Leads | Qualified | Meetings | Per qualified lead | Before |"]
    lines += ["|---|---|---|---|---|---|---|"]
    for c in week["channels"]:
        old = before.get(c["channel"], {"spend": 0, "qualified": 0})
        lines.append(
            f"| {c['channel']} | {price(c['spend'], 1)} | {c['leads']} | {c['qualified']} "
            f"| {c['meetings']} | {price(c['spend'], c['qualified'])} "
            f"| {price(old['spend'], old['qualified'])} |"
        )
    lines += ["", f"## Cities, last {CITY_WEEKS} weeks", ""]
    lines += ["| City | Spend | Qualified | Meetings | Per meeting |", "|---|---|---|---|---|"]
    for c in week["cities"]:
        lines.append(
            f"| {c['city']} | {price(c['spend'], 1)} | {c['qualified']} | {c['meetings']} "
            f"| {price(c['spend'], c['meetings'])} |"
        )
    lines += ["", "## Experiments", ""]
    lines += [f"- **{r['plan'].id} {r['plan'].name}:** {verdict(r)}" for r in week["experiments"]]
    return "\n".join(lines) + "\n"
