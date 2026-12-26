import pytest

from lunchlever import ads

GOOD = {
    "id": "a",
    "platform": "LinkedIn",
    "lang": "de",
    "persona": "hr",
    "angle": "number",
    "headline": "7,80 € pro Mittagessen: Was kostet das Ihr Team?",
    "text": "Rechnen Sie es in einer Minute aus, mit den Werten für 2027.",
}


def test_a_good_ad_has_no_problems():
    assert ads.problems(GOOD) == []


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({"headline": "x" * 71}, "71 characters"),
        ({"text": "Bis zu 8,90 € pro Tag"}, "8,90 is not in the facts"),
        ({"text": "Bis zu 7.80 € pro Tag"}, "not written the de way"),
        ({"text": "Komplett steuerfrei"}, "promises too much"),
        ({"platform": "Meta"}, "27 are recommended"),
        ({"text": "Schon 500 Firmen machen mit"}, "500 is not in the facts"),
    ],
)
def test_each_rule_finds_its_mistake(change, expected):
    assert expected in "; ".join(ads.problems(GOOD | change))


def test_last_years_numbers_are_refused():
    assert ads.problems(GOOD | {"text": "Bis zu 7,67 € pro Tag"})


def test_twins_are_found_only_on_the_same_platform_and_language():
    twin = GOOD | {"id": "b", "headline": GOOD["headline"].replace("Ihr", "Ihrem")}
    assert ads.twins([GOOD, twin]) == {"b": "a"}
    assert ads.twins([GOOD, twin | {"platform": "Meta"}]) == {}
    assert ads.review([GOOD, twin])[1]["problems"] == ["nearly the same as a"]


def test_the_published_ads_pass_every_rule():
    from pathlib import Path

    drafts = ads.read(Path(__file__).parent.parent / "ads" / "variants.json")
    assert len(drafts) == 24
    assert [ad["id"] for ad in ads.review(drafts) if ad["problems"]] == []
