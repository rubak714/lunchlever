"""Ad variants: written by Claude, checked by plain rules, released by a person."""

import json
import re
from difflib import SequenceMatcher
from pathlib import Path

from .tax import FACTS, limit

# The lengths each platform recommends, before it may cut the text.
# LinkedIn: business.linkedin.com/advertise/ads/sponsored-content/single-image-ads/specs
# Meta: facebook.com/business/ads-guide/update/image/facebook-feed/link-clicks
LIMITS = {"LinkedIn": {"headline": 70, "text": 150}, "Meta": {"headline": 27, "text": 150}}

# A subsidy at the full limit is usually flat-taxed, so these words promise too much.
PROMISES = {
    "de": ("steuerfrei", "garantiert", "nr. 1", "kostenlos"),
    "en": ("tax-free", "tax free", "guaranteed", "no. 1", "for free"),
}


def known_numbers() -> set[str]:
    """Every number an ad may contain. All of them come from facts.json."""
    year = FACTS["default_year"]
    cents = (FACTS["meal_value_cents"][year], FACTS["top_up_cents"], limit(year))
    return {f"{c / 100:.2f}" for c in cents} | {
        year,
        str(FACTS["flat_tax_percent"]),
        str(FACTS["no_absence_records_up_to"]),
    }


def problems(ad: dict) -> list[str]:
    found = []
    for field, longest in LIMITS[ad["platform"]].items():
        if len(ad[field]) > longest:
            found.append(f"{field} has {len(ad[field])} characters, {longest} are recommended")
    words = f"{ad['headline']} {ad['text']}"
    for number in re.findall(r"\d+(?:[.,]\d+)?", words):
        comma = "," in number
        if number.replace(",", ".") not in known_numbers():
            found.append(f"{number} is not in the facts")
        elif not number.isdigit() and comma != (ad["lang"] == "de"):
            found.append(f"{number} is not written the {ad['lang']} way")
    found += [f"promises too much: {w}" for w in PROMISES[ad["lang"]] if w in words.lower()]
    return found


def twins(ads: list[dict], same: float = 0.8) -> dict[str, str]:
    """Ads that say nearly the same as an earlier one. Testing both would waste money."""
    found = {}
    for i, ad in enumerate(ads):
        for other in ads[:i]:
            if (ad["platform"], ad["lang"]) != (other["platform"], other["lang"]):
                continue
            a, b = (f"{x['headline']} {x['text']}".lower() for x in (ad, other))
            if SequenceMatcher(None, a, b).ratio() >= same:
                found[ad["id"]] = other["id"]
                break
    return found


def review(ads: list[dict]) -> list[dict]:
    """The same ads, each with its list of problems."""
    copies = twins(ads)
    return [
        ad
        | {
            "problems": problems(ad)
            + ([f"nearly the same as {copies[ad['id']]}"] if ad["id"] in copies else [])
        }
        for ad in ads
    ]


def read(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))
