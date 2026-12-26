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
    tier = "A" if total >= 6 else "B" if total >= 4 else "C"
    return tier, [reason for _, reason in points]


def euros(cents: int, lang: str) -> str:
    """1234567 becomes 12,345.67 € in English and 12.345,67 € in German."""
    text = f"{cents / 100:,.2f}"
    if lang == "de":
        text = text.translate(str.maketrans(",.", ".,"))
    return f"{text} €"


def follow_up(lead: dict) -> list[dict]:
    """Two email drafts with the lead's own numbers. No consent, no drafts."""
    if not lead["consent"]:
        return []  # section 7 (2) No. 2 UWG asks for express consent before an advertising email
    year = tax.FACTS["default_year"]
    cost = tax.calculate(year, *(lead[k] for k in ("people", "lunches", "price", "subsidy")))
    lang = lead["lang"]

    def money(cents: int) -> str:
        return euros(cents, lang)

    if lang == "de":
        numbers = (
            f"Ihr Zuschuss von {money(lead['subsidy'])} liegt über der Grenze von "
            f"{money(cost['limit'])}. Dann zählt er ganz als Gehalt."
            if cost["status"] == "over_limit"
            else f"Für {lead['people']} Personen und {lead['lunches']} Mittagessen im Monat kostet "
            f"Ihr Zuschuss {money(cost['total'])} pro Monat, davon "
            f"{money(cost['flat_tax'] + cost['soli'])} Pauschalsteuer und Soli."
        )
        tip = f"Ohne Pauschalsteuer bleibt ein Zuschuss bis {money(cost['tax_free_up_to'])}."
        return [
            {
                "day": 0,
                "subject": "Ihre Zahlen aus dem Mittagsrechner",
                "body": f"Guten Tag,\n\n{numbers}\n{tip}\n\nPasst das zu Ihrem Budget für "
                f"{lead['company']}?\n\nAbmelden: Antworten Sie einfach mit Stopp.",
            },
            {
                "day": 4,
                "subject": f"Mittagessen in {lead['city']}: eine Frage",
                "body": "Guten Tag,\n\nwas ist Ihnen beim Mittagessen im Team wichtiger: "
                "feste Kosten oder freie Auswahl?\nEine kurze Antwort genügt, dann rechne ich "
                "Ihnen genau diesen Fall aus.\n\nAbmelden: Antworten Sie einfach mit Stopp.",
            },
        ]
    numbers = (
        f"Your subsidy of {money(lead['subsidy'])} is above the limit of "
        f"{money(cost['limit'])}. All of it then counts as salary."
        if cost["status"] == "over_limit"
        else f"For {lead['people']} people and {lead['lunches']} lunches a month, your subsidy "
        f"costs {money(cost['total'])} a month, including "
        f"{money(cost['flat_tax'] + cost['soli'])} flat tax and solidarity surcharge."
    )
    tip = f"A subsidy of up to {money(cost['tax_free_up_to'])} needs no flat tax."
    return [
        {
            "day": 0,
            "subject": "Your numbers from the lunch calculator",
            "body": f"Hello,\n\n{numbers}\n{tip}\n\nDoes that fit your budget at "
            f"{lead['company']}?\n\nTo unsubscribe, just reply with stop.",
        },
        {
            "day": 4,
            "subject": f"Lunch in {lead['city']}: one question",
            "body": "Hello,\n\nwhat matters more for lunch in your team: fixed costs or free "
            "choice?\nA short answer is enough, and I will work out exactly that case for you."
            "\n\nTo unsubscribe, just reply with stop.",
        },
    ]
