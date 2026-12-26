"""Invents twelve weeks of ads and leads for a company that does not exist.

Because I set the true cost per lead here, I can check later whether an experiment found the truth.
"""

import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

from .leads import score
from .store import TABLES

FIRST_DAY = date(2026, 9, 28)  # a Monday
WEEKS = 12
MISSING = ("Meta", date(2026, 12, 16))  # this day is missing in the export

# ad, channel, city, language, first week, last week, euros a week, TRUE euros per lead
ADS = [
    ("li-berlin-pdf", "LinkedIn", "Berlin", "de", 0, 8, 640, 95),
    ("li-berlin-calculator", "LinkedIn", "Berlin", "de", 0, 8, 640, 62),
    ("li-hamburg-german", "LinkedIn", "Hamburg", "de", 8, 12, 600, 90),
    ("li-hamburg-english", "LinkedIn", "Hamburg", "en", 8, 12, 600, 80),
    ("li-berlin-always", "LinkedIn", "Berlin", "de", 8, 12, 700, 70),
    ("meta-munich-number", "Meta", "Munich", "de", 0, 10, 420, 45),
    ("meta-munich-question", "Meta", "Munich", "de", 0, 10, 420, 45),
    ("meta-berlin-always", "Meta", "Berlin", "de", 0, 12, 450, 38),
    ("meta-hamburg-always", "Meta", "Hamburg", "de", 3, 12, 300, 52),
]
# Meta brings cheap leads from small teams, LinkedIn fewer from larger ones.
TEAM_SIZES = {"LinkedIn": (3.7, 0.8), "Meta": (2.7, 0.8)}
MEETING_CHANCE = {"A": 0.45, "B": 0.20, "C": 0.03}
BUDGETS = {"LinkedIn": 780_000, "Meta": 650_000}


def poisson(rng: random.Random, mean: float) -> int:
    limit, product, count = math.exp(-mean), rng.random(), 0
    while product > limit:
        product *= rng.random()
        count += 1
    return count


def lead(rng: random.Random, number: int, day: date, ad: tuple) -> dict:
    ad_id, channel, city, lang = ad[:4]
    people = max(1, min(900, round(rng.lognormvariate(*TEAM_SIZES[channel]))))
    row = {
        "id": number,
        "created": day.isoformat(),
        "email": f"person{number}@company{number}.example",
        "company": f"Company {number}",
        "city": city if rng.random() < 0.9 else "Leipzig",
        "people": people,
        "lang": lang,
        "role": rng.choices(["office", "hr", "finance", "other"], [45, 25, 12, 18])[0],
        "start": rng.choices(["now", "quarter", "later"], [25, 40, 35])[0],
        "consent": int(rng.random() < 0.7),
        "ad_id": ad_id if rng.random() > 0.05 else "",  # some links lose their tag
        "meeting_on": "",
    }
    row["tier"] = score(row)[0]
    if rng.random() < MEETING_CHANCE[row["tier"]]:
        row["meeting_on"] = (day + timedelta(days=rng.randint(3, 12))).isoformat()
    return row


def invent(seed: int = 2026) -> dict[str, list[dict]]:
    rng = random.Random(seed)  # noqa: S311
    ads, leads = [], []
    for offset in range(WEEKS * 7):
        day = FIRST_DAY + timedelta(days=offset)
        for ad in ADS:
            ad_id, channel, city, _, start, end, weekly, cost_per_lead = ad
            if not start <= offset // 7 < end:
                continue
            spend = weekly / 7 * rng.uniform(0.85, 1.15)
            clicks = poisson(rng, spend / (6.5 if channel == "LinkedIn" else 1.6))
            fresh = [
                lead(rng, len(leads) + 1 + i, day, ad)
                for i in range(poisson(rng, spend / cost_per_lead))
            ]
            claimed = len(fresh)
            for original in fresh:
                leads.append(original)
                if rng.random() < 0.04:  # sent the form twice, and the platform counts both
                    leads.append(dict(original))
                    claimed += 1
            if (channel, day) != MISSING:
                ads.append(
                    {
                        "day": day.isoformat(),
                        "channel": channel,
                        "ad_id": ad_id,
                        "city": city,
                        "spend": round(spend * 100),
                        "impressions": clicks * rng.randint(90, 160),
                        "clicks": clicks,
                        "platform_leads": claimed,
                    }
                )
    for week in (2, 7):
        test = lead(rng, len(leads) + 1, FIRST_DAY + timedelta(weeks=week), ADS[7])
        leads.append(test | {"email": "team@test.example", "company": "Test", "meeting_on": ""})
    leads.sort(key=lambda row: row["created"])
    for number, row in enumerate(leads, 1):
        row["id"] = number
    budgets = [
        {"month": month, "channel": channel, "planned": planned}
        for month in ("2026-10", "2026-11", "2026-12")
        for channel, planned in BUDGETS.items()
    ]
    return {"ads_daily": ads, "leads": leads, "budgets": budgets}


def write(folder: Path, seed: int = 2026) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    tables = invent(seed)
    for table in TABLES:
        with open(folder / f"{table}.csv", "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, tables[table][0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(tables[table])
