import pytest

from lunchlever.leads import check, follow_up, score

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


def test_no_consent_no_draft():
    assert follow_up(check(GOOD | {"consent": False})) == []


def test_drafts_use_the_numbers_and_the_language_of_the_lead():
    first, second = follow_up(check(GOOD))
    assert "Pauschalsteuer" in first["body"] and "Stopp" in second["body"]
    english = follow_up(check(GOOD | {"lang": "en", "people": 40}))[0]["body"]
    assert "5,154.75 €" in english and "474.75 €" in english


def test_draft_over_the_limit_names_the_limit_and_no_total():
    body = follow_up(check(GOOD | {"lang": "en", "price": 1500, "subsidy": 900}))[0]["body"]
    assert "above the limit of 7.80 €" in body
    assert "costs" not in body
