"""What a daily lunch subsidy costs an employer in Germany. All money is in whole cents."""

import json
from pathlib import Path

FACTS = json.loads(Path(__file__).with_name("facts.json").read_text(encoding="utf-8"))


def limit(year: str) -> int:
    """The highest daily subsidy that still counts as a meal and not as salary."""
    return FACTS["meal_value_cents"][year] + FACTS["top_up_cents"]


def calculate(year: str, people: int, lunches: int, price: int, subsidy: int) -> dict:
    """Monthly cost. `lunches` is per person and month, `price` and `subsidy` are per lunch."""
    if subsidy > price:
        raise ValueError("the subsidy may not be higher than the price of the lunch")
    value = FACTS["meal_value_cents"][year]
    employee = price - subsidy
    meals = people * lunches
    # The employee's own share is taken off the official value, not off the real price.
    taxable = min(subsidy, max(0, value - employee))
    result = {
        "limit": limit(year),
        "tax_free_up_to": min(limit(year), max(0, price - value)),
        "employee_pays": employee,
        "meals": meals,
        "subsidy": meals * subsidy,
        "absence_records": lunches > FACTS["no_absence_records_up_to"],
    }
    if subsidy > limit(year):
        # The whole subsidy becomes salary, and that depends on each person. No number is honest.
        return result | {"status": "over_limit"}
    tax = (meals * taxable * FACTS["flat_tax_percent"] + 50) // 100
    soli = tax * FACTS["soli_per_mille_of_tax"] // 1000
    return result | {
        "status": "flat_tax" if taxable else "no_tax",
        "taxable_per_lunch": taxable,
        "flat_tax": tax,
        "soli": soli,
        "total": meals * subsidy + tax + soli,
    }
