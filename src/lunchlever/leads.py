"""Check, score and answer a lead from the calculator. Nothing here sends a message."""

import re

from . import tax

CITIES = ("Berlin", "Hamburg", "Munich")
ROLES = ("office", "hr", "finance", "other")
STARTS = ("now", "quarter", "later")


def check(data: dict) -> dict:
    """Return a clean lead, or raise ValueError with every problem at once."""
    problems = []

    def text(key: str, longest: int) -> str:
        value = data.get(key)
        value = value.strip() if isinstance(value, str) else ""
        if not value or len(value) > longest:
            problems.append(f"{key}: 1 to {longest} characters")
        return value

    def number(key: str, low: int, high: int) -> int:
        value = data.get(key)
        if type(value) is not int or not low <= value <= high:
            problems.append(f"{key}: a whole number from {low} to {high}")
            return low
        return value

    def choice(key: str, options: tuple) -> str:
        if data.get(key) not in options:
            problems.append(f"{key}: one of {', '.join(options)}")
        return data.get(key)

    lead = {
        "email": text("email", 200).lower(),
        "company": text("company", 120),
        "city": text("city", 60),
        "people": number("people", 1, 20_000),
        "lunches": number("lunches", 1, 23),
        "price": number("price", 100, 5_000),
        "subsidy": number("subsidy", 0, 5_000),
        "lang": choice("lang", ("de", "en")),
        "role": choice("role", ROLES),
        "start": choice("start", STARTS),
        "consent": data.get("consent") is True,
        "ad_id": data["ad_id"][:80] if isinstance(data.get("ad_id"), str) else "",
    }
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s.]+", lead["email"]):
        problems.append("email: not an address")
    if lead["subsidy"] > lead["price"]:
        problems.append("subsidy: not more than the price")
    if problems:
        raise ValueError("; ".join(problems))
    return lead


def score(lead: dict) -> tuple[str, list[str]]:
    """A for a call today, B for a follow-up, C for the newsletter pile, with the reasons."""
    points = []
    if lead["people"] >= 50:
        points.append((3, "50 people or more"))
    elif lead["people"] >= 20:
        points.append((2, "20 to 49 people"))
    elif lead["people"] >= 10:
        points.append((1, "10 to 19 people"))
    if lead["start"] == "now":
        points.append((2, "wants to start now"))
    elif lead["start"] == "quarter":
        points.append((1, "wants to start this quarter"))
    if lead["city"] in CITIES:
        points.append((1, f"launch city {lead['city']}"))
    if lead["role"] != "other":
        points.append((1, f"works in {lead['role']}"))
    total = sum(p for p, _ in points)
    tier = "A" if total >= 5 else "B" if total >= 3 else "C"
    return tier, [reason for _, reason in points]
