"""Turn a free-text enquiry into checked facts. A fact without its words in the text is dropped."""

import re

CITIES = (
    "Berlin Bonn Bremen Cologne Dortmund Dresden Düsseldorf Essen Frankfurt Hamburg Hannover Köln "
    "Leipzig Mannheim Munich München Münster Nuremberg Nürnberg Potsdam Stuttgart"
).split()
DIETS = {
    "vegetarian": r"vegetari\w*",
    "vegan": r"vegan\w*",
    "gluten-free": r"gluten\w*(?:[- ]free)?",
    "lactose-free": r"la[ck]tose\w*(?:[- ]free)?",
    "halal": r"halal\w*",
    "kosher": r"kos(?:h|ch)er\w*",
}
NUMBER_WORDS = {
    1: "one|ein(?:en|em)?",
    2: "two|zwei",
    3: "three|drei",
    4: "four|vier",
    5: "five|fünf",
}
FIELDS = ("company_size", "location", "request", "days_per_week", "diets")
PEOPLE = (
    r"(?:people|persons|employees|colleagues|staff|heads|guests|"
    r"Personen|Leute|Mitarbeit\w+|Kolleg\w+|Gästen?|Beschäftigten?)"
)


def fact(value, quote: str) -> dict:
    return {"value": value, "quote": quote}


def read_with_rules(message: str) -> dict:
    """The baseline: patterns only. It is fast and free, and blind to everything unexpected."""
    found = {}
    size = re.search(
        rf"(?<![-–\d])(?<!- )(?<!– )(?<!to )(?<!bis )(\d{{1,5}})\s+(?:\w+\s+)?{PEOPLE}\b"
        r"|\b(?:team of|Team von|we are|wir sind)\s+(\d{1,5})\b",
        message,
        re.IGNORECASE,
    )
    if size:
        found["company_size"] = fact(int(size[1] or size[2]), size[0])
    city = re.search(rf"\b(?:in|near|bei|aus|nach|ist)\s+({'|'.join(CITIES)})\b", message)
    if city:
        found["location"] = fact(city[1], city[0])
    for number, names in NUMBER_WORDS.items():
        days = re.search(
            rf"\b(?:{number}|{names})\s+(?:days?|Tagen?|times|mal)\b", message, re.IGNORECASE
        )
        if days:
            found["days_per_week"] = fact(number, days[0])
            break
    diets = {name: re.search(p, message, re.IGNORECASE) for name, p in DIETS.items()}
    diets = {name: hit[0] for name, hit in diets.items() if hit}
    if diets:
        found["diets"] = fact(list(diets), next(iter(diets.values())))
    wish = re.search(
        r"[^.!?\n]*\b(?:need|want|looking for|interested|can you|could you|do you|quote|offer|"
        r"brauchen|suchen|möchten|interess\w+|können Sie|haben Sie|bieten Sie|Angebot)\b[^.!?\n]*",
        message,
        re.IGNORECASE,
    )
    if wish:
        found["request"] = fact(wish[0].strip(), wish[0].strip())
    return found


def check(facts: dict, message: str) -> tuple[dict, list[str]]:
    """Keep only facts whose quote is in the message. Say what was dropped, and why."""
    text = " ".join(message.split()).lower()
    kept, dropped = dict.fromkeys(FIELDS), []
    for name, item in facts.items():
        if name not in FIELDS or not item or item["value"] in (None, "", []):
            continue
        quote = " ".join(str(item["quote"]).split()).lower()
        value = item["value"]
        if not quote or quote not in text:
            dropped.append(f"{name}: the quote is not in the message")
        elif name == "company_size" and not (type(value) is int and str(value) in quote):
            dropped.append(f"{name}: {value} is not in its quote")
        elif name == "location" and str(value).lower() not in quote:
            dropped.append(f"{name}: {value} is not in its quote")
        elif name == "location" and not re.fullmatch(r"[^\W\d_][\w .\-()/]{1,39}", value):
            dropped.append(f"{name}: does not look like a place")
        elif name == "days_per_week" and value not in (1, 2, 3, 4, 5, 6, 7):
            dropped.append(f"{name}: {value} is not a number of days")
        elif name == "diets" and not set(value) <= set(DIETS):
            dropped.append(f"{name}: unknown diet")
        else:
            kept[name] = item
    return kept, dropped
