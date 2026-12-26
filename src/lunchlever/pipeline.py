"""From an enquiry to a draft reply in the queue. A person decides, and nothing is sent."""

import json
from datetime import UTC, datetime
from sqlite3 import Connection

from .catalogue import products, search
from .enquiry import check, read_with_rules
from .qualify import qualify_lead

LONGEST = 4_000
TEXT = {
    "en": {
        "hello": "Hello,\n\nthank you for your enquiry.",
        "facts": "I understood: {}.",
        "company_size": "{} people",
        "location": "in {}",
        "days_per_week": "{} days a week",
        "match": "These products could fit:",
        "none": "I found nothing in our catalogue that clearly fits. A colleague will look at it.",
        "ask": "To answer properly, I still need to know:",
        "questions": {
            "company_size": "For how many people is the lunch?",
            "location": "In which city is your office?",
            "request": "What are you looking for?",
        },
        "end": "Prices come from a colleague, after a check of your details.",
    },
    "de": {
        "hello": "Guten Tag,\n\nvielen Dank für Ihre Anfrage.",
        "facts": "Ich habe verstanden: {}.",
        "company_size": "{} Personen",
        "location": "in {}",
        "days_per_week": "{} Tage pro Woche",
        "match": "Diese Produkte könnten passen:",
        "none": "In unserem Katalog passt nichts eindeutig. Eine Kollegin oder ein Kollege "
        "sieht es sich an.",
        "ask": "Für eine gute Antwort fehlt mir noch:",
        "questions": {
            "company_size": "Für wie viele Personen ist das Mittagessen?",
            "location": "In welcher Stadt ist Ihr Büro?",
            "request": "Was suchen Sie genau?",
        },
        "end": "Preise nennen wir Ihnen, nachdem ein Mensch Ihre Angaben geprüft hat.",
    },
}


def language(message: str) -> str:
    german = {"wir", "und", "für", "ein", "eine", "ist", "sind", "bitte", "mit", "guten", "hallo"}
    return "de" if len(german & set(message.lower().split())) >= 2 else "en"


def draft(facts: dict, matches: list[dict], missing: list[str], lang: str) -> str:
    """A template on purpose: every sentence is ours, every product carries its source."""
    text = TEXT[lang]
    lines = [text["hello"]]
    known = [
        text[name].format(facts[name]["value"])
        for name in ("company_size", "location", "days_per_week")
        if facts[name]
    ]
    if known:
        lines.append(text["facts"].format(", ".join(known)))
    fitting = [m for m in matches if m["fits"]]
    if fitting:
        lines.append(text["match"])
        for match in fitting:
            product = products()[match["id"]]
            lines.append(f"- {product['name']} [{product['id']}, {product['version']}]")
    else:
        lines.append(text["none"])
    if missing:
        lines.append(text["ask"])
        lines += [f"- {text['questions'][name]}" for name in missing]
    return "\n".join([*lines, "", text["end"]])


def hints(facts: dict) -> str:
    """Say checked facts in the words of the catalogue, whatever words the sender used."""
    words = list(facts["diets"]["value"]) if facts["diets"] else []
    if facts["days_per_week"]:
        words.append("hybrid" if 2 <= facts["days_per_week"]["value"] <= 4 else "daily")
    return " ".join(words)


def rules(message: str) -> tuple[dict, str]:
    return read_with_rules(message), "rules"


def process(message: str, read=rules, qualify=qualify_lead) -> dict:
    raw, reader = read(message)
    facts, dropped = check(raw, message)
    size = facts["company_size"]["value"] if facts["company_size"] else None
    matches = search(f"{message} {hints(facts)}")
    for match in matches:
        product = products()[match["id"]]
        fits = size is None or product["min_people"] <= size <= product["max_people"]
        match["fits"] = fits
    record = {
        name: facts[name]["value"] if facts[name] else None
        for name in ("company_size", "location", "request")
    }
    try:
        answer = qualify(record)
        status, missing = answer["status"], answer["missing"]
    except NotImplementedError:
        status, missing = "not_qualified_yet", []
    lang = language(message)
    return {
        "reader": reader,
        "lang": lang,
        "facts": facts,
        "dropped": dropped,
        "matches": matches,
        "status": status,
        "missing": missing,
        "draft": draft(facts, matches, missing, lang),
    }


class Conflict(Exception):
    """The enquiry is known with another text, or somebody has decided already."""


def log(db: Connection, enquiry_id: str, action: str, note: str) -> None:
    now = datetime.now(UTC).isoformat(timespec="seconds")
    db.execute(
        "INSERT INTO audit (enquiry_id, at, action, note) VALUES (?, ?, ?, ?)",
        (enquiry_id, now, action, note),
    )


def get(db: Connection, enquiry_id: str) -> dict | None:
    row = db.execute("SELECT * FROM enquiries WHERE id = ?", (enquiry_id,)).fetchone()
    if row is None:
        return None
    audit = db.execute(
        "SELECT at, action, note FROM audit WHERE enquiry_id = ? ORDER BY id", (enquiry_id,)
    )
    return dict(row) | {"result": json.loads(row["result"]), "audit": [dict(a) for a in audit]}


def receive(db: Connection, enquiry_id: str, message: str, **steps) -> dict:
    """Put an enquiry in the queue. The same id and text again changes nothing."""
    known = get(db, enquiry_id)
    if known:
        if known["message"] != message:
            raise Conflict(f"{enquiry_id} is already used for another message")
        return known
    result = process(message, **steps)
    with db:
        db.execute(
            "INSERT INTO enquiries VALUES (?, ?, ?, 'waiting')",
            (enquiry_id, message, json.dumps(result, ensure_ascii=False)),
        )
        log(db, enquiry_id, "drafted", f"read by {result['reader']}")
    return get(db, enquiry_id)


def decide(db: Connection, enquiry_id: str, decision: str, reason: str) -> dict:
    """Store what a person decided. This is the last step: there is no code that sends."""
    with db:
        done = db.execute(
            "UPDATE enquiries SET state = ? WHERE id = ? AND state = 'waiting'",
            (decision, enquiry_id),
        )
        if not done.rowcount:
            raise Conflict(f"{enquiry_id} is not waiting for a decision")
        log(db, enquiry_id, decision, reason)
    return get(db, enquiry_id)
