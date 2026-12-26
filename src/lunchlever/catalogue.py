"""Find products of the invented supplier BrightLunch by their words (BM25, no embeddings)."""

import json
import re
from collections import Counter
from functools import cache
from math import log
from pathlib import Path

DATA = Path(__file__).parent / "data"
# Words that appear in nearly every enquiry and say nothing about a product.
STOP = set(
    """a about all an and any are at by can day days do every for from i in is it lunch me my need
    needs not now of offer office on or our people please quote so some team that the there this to
    us we week with you your
    alle als am an angebot auch auf bei bieten bitte büro das der die ein eine einen für haben im
    ist mit mittagessen nur oder personen pro sie suchen tag tage und uns unser unsere von wir woche
    zu
    one two three four five zwei drei vier fünf""".split()  # numbers are facts, not products
)


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-zäöüß]{2,}", text.lower()) if w not in STOP]


@cache
def products() -> dict[str, dict]:
    rows = json.loads((DATA / "catalogue.json").read_text(encoding="utf-8"))
    return {row["id"]: row for row in rows}


@cache
def index() -> dict[str, Counter]:
    return {
        key: Counter(words(f"{p['name']} {p['text']} {' '.join(p['tags'])}"))
        for key, p in products().items()
    }


def search(text: str, top: int = 3) -> list[dict]:
    """The best matches with their ID and the words that matched. No match gives an empty list."""
    docs = index()
    average = sum(d.total() for d in docs.values()) / len(docs)
    found = []
    for key, doc in docs.items():
        score, hits = 0.0, []
        for word in sorted(set(words(text))):
            count = doc[word]
            if not count:
                continue
            seen_in = sum(1 for d in docs.values() if d[word])
            rare = log(1 + (len(docs) - seen_in + 0.5) / (seen_in + 0.5))
            score += rare * count * 2.2 / (count + 1.2 * (0.25 + 0.75 * doc.total() / average))
            hits.append(word)
        if score:
            found.append({"id": key, "score": round(score, 3), "matched": hits})
    return sorted(found, key=lambda f: (-f["score"], f["id"]))[:top]
