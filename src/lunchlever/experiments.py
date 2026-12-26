"""An experiment is a small file, written before the money is spent."""

import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from sqlite3 import Connection

from .stats import p_value
from .store import query

METRICS = ("leads", "qualified", "meetings")


@dataclass(frozen=True)
class Experiment:
    id: str
    name: str
    hypothesis: str
    setup: str
    metric: str  # what a euro should buy more of
    control: str  # ad_id
    variant: str  # ad_id
    start: date
    budget: int  # euros for both arms together, decided before the start

    def __post_init__(self):
        if self.metric not in METRICS:
            raise ValueError(f"{self.id}: metric must be one of {', '.join(METRICS)}")
        if self.control == self.variant:
            raise ValueError(f"{self.id}: control and variant are the same ad")


def read(folder: Path) -> list[Experiment]:
    files = sorted(folder.glob("*.toml"))
    return [Experiment(**tomllib.loads(f.read_text(encoding="utf-8"))) for f in files]


def judge(db: Connection, plan: Experiment, today: date = date.max, alpha: float = 0.05) -> dict:
    """Scale or kill, but only when the planned budget is spent. `today` is the last known day."""
    arms = {"control": plan.control, "variant": plan.variant}
    window = {"start": plan.start.isoformat(), "today": today.isoformat()}
    days = query(db, "experiment_days", **window, **arms)
    spent, last_day = 0, None
    for row in days:
        spent += row["spend"]
        last_day = row["day"]
        if spent >= plan.budget * 100:
            break  # later results do not count, or I could simply wait for a lucky week
    result = {"plan": plan, "spent": spent, "last_day": last_day}
    for arm, ad_id in arms.items():
        values = {"ad_id": ad_id, "start": plan.start.isoformat(), "end": last_day or ""}
        result[arm] = query(db, "experiment_arm", **values)[0]
    variant, control = result["variant"], result["control"]
    if spent < plan.budget * 100:
        return result | {"verdict": "running", "p": None}
    share = variant["spend"] / (variant["spend"] + control["spend"])
    p = p_value(variant[plan.metric], control[plan.metric], share)
    return result | {"verdict": "scale" if p <= alpha else "kill", "p": p}
