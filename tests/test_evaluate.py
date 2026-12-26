from pathlib import Path

import pytest

from lunchlever import catalogue
from lunchlever.enquiry import fact
from lunchlever.evaluate import read_cases, run

CASES = read_cases(Path(__file__).parent.parent / "evals" / "cases.jsonl")


def test_the_answer_key_only_uses_known_products():
    assert len({c["id"] for c in CASES}) == len(CASES)
    assert {p for c in CASES for p in c["products"]} <= set(catalogue.products())


@pytest.mark.parametrize(
    ("key", "quote", "outcome"),
    [(80, "80", "right"), (8, "80", "wrong"), (None, "80", "invented"), (80, "none", "missed")],
)
def test_every_outcome_has_its_own_column(key, quote, outcome):
    case = {
        "id": "x",
        "message": "80 bicycles",
        "company_size": key,
        "location": None,
        "days_per_week": None,
        "diets": [],
        "products": [],
    }
    result = run([case], read=lambda m: ({"company_size": fact(80, quote)}, "fixed"))
    assert result["facts"]["company_size"][outcome] == 1
    assert result["facts"]["location"]["right"] == 1
    assert result["nothing_offered_when_nothing_fits"] == [1, 1]
