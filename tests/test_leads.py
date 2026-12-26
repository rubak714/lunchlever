import pytest

from lunchlever.leads import check, score

GOOD = {
    "email": " Kim@Firma.example ",
    "company": "Firma",
    "city": "Berlin",
    "people": 60,
    "lunches": 15,
    "price": 950,
    "subsidy": 780,
    "lang": "de",
    "role": "office",
    "start": "now",
    "consent": True,
    "ad_id": "li-de-01",
}


def test_a_good_lead_is_cleaned():
    lead = check(GOOD)
    assert lead["email"] == "kim@firma.example"
    assert lead["consent"] is True


@pytest.mark.parametrize(
    "change",
    [
        {"email": "kim"},
        {"email": None},
        {"company": ""},
        {"company": "x" * 121},
        {"people": 0},
        {"people": "60"},
        {"people": True},
        {"lunches": 24},
        {"subsidy": 951},
        {"lang": "fr"},
        {"role": ["office"]},
    ],
)
def test_bad_values_are_refused(change):
    with pytest.raises(ValueError, match=next(iter(change))):
        check(GOOD | change)


def test_all_problems_come_at_once():
    with pytest.raises(ValueError) as error:
        check({})
    assert str(error.value).count(";") >= 8


def test_only_a_real_yes_is_consent():
    assert check(GOOD | {"consent": "true"})["consent"] is False


def test_scores_and_reasons():
    assert score(check(GOOD))[0] == "A"
    tier, reasons = score(check(GOOD | {"people": 25, "start": "later"}))
    assert (tier, reasons) == (
        "B",
        ["20 to 49 people", "launch city Berlin", "works in office"],
    )
    small = GOOD | {"people": 5, "start": "later", "city": "Bremen", "role": "other"}
    assert score(check(small)) == ("C", [])
