"""Compare what a reader found with an answer key, and count honestly."""

import json
from collections import Counter
from pathlib import Path

from .pipeline import process

FACTS = ("company_size", "location", "days_per_week", "diets")


def read_cases(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def saved(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run(cases: list[dict], **steps) -> dict:
    """Per fact: right, wrong (another value), missed (stated but not found), invented."""
    counts = {name: Counter(right=0, wrong=0, missed=0, invented=0) for name in FACTS}
    hits, wanted, silent, unrelated, failures, readers = 0, 0, 0, 0, [], Counter()
    for case in cases:
        result = process(case["message"], **steps)
        readers[result["reader"]] += 1
        for name in FACTS:
            item, key = result["facts"][name], case[name] or None
            value = item["value"] if item else None
            if name == "diets":
                value, key = sorted(value or []) or None, sorted(key or []) or None
            outcome = (
                "right"
                if value == key
                else "missed"
                if value is None
                else "invented"
                if key is None
                else "wrong"
            )
            counts[name][outcome] += 1
            if outcome != "right":
                failures.append(f"{case['id']} {name}: {outcome}, key {key}, found {value}")
        found = [m["id"] for m in result["matches"]]
        if case["products"]:
            wanted += 1
            hits += bool(set(found) & set(case["products"]))
            if not set(found) & set(case["products"]):
                failures.append(f"{case['id']} products: key {case['products']}, found {found}")
        else:
            unrelated += 1
            silent += not found
            if found:
                failures.append(f"{case['id']} products: nothing fits, found {found}")
    return {
        "cases": len(cases),
        "read_by": dict(readers),
        "facts": {name: dict(c) for name, c in counts.items()},
        "right_product_in_top_3": [hits, wanted],
        "nothing_offered_when_nothing_fits": [silent, unrelated],
        "failures": failures,
    }


def table(result: dict) -> str:
    lines = [f"{result['cases']} cases, read by {result['read_by']}", ""]
    lines += [f"{'':15}{'right':>8}{'wrong':>8}{'missed':>8}{'invented':>10}"]
    for name, c in result["facts"].items():
        lines.append(f"{name:15}{c['right']:>8}{c['wrong']:>8}{c['missed']:>8}{c['invented']:>10}")
    for key in ("right_product_in_top_3", "nothing_offered_when_nothing_fits"):
        lines.append(f"{key.replace('_', ' ')}: {result[key][0]} of {result[key][1]}")
    return "\n".join([*lines, "", "What went wrong:", *(f"  {f}" for f in result["failures"])])
