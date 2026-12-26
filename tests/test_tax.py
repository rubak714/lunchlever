import pytest

from lunchlever.tax import FACTS, calculate, limit


def test_limits_match_the_published_ones():
    assert limit("2026") == 767
    assert limit("2027") == 780


def test_daily_value_is_a_thirtieth_of_the_monthly_one():
    assert FACTS["meal_value_cents"] == {"2026": round(13700 / 30), "2027": 14100 // 30}


def test_employee_who_pays_the_meal_value_leaves_no_tax():
    r = calculate("2027", people=40, lunches=15, price=1250, subsidy=780)
    assert r["employee_pays"] == 470
    assert r["status"] == "no_tax"
    assert r["total"] == 40 * 15 * 780


def test_flat_tax_on_the_missing_share():
    r = calculate("2027", people=40, lunches=15, price=950, subsidy=780)
    assert r["taxable_per_lunch"] == 470 - 170
    assert r["flat_tax"] == 45_000  # 600 lunches x 3.00 euros x 25 percent
    assert r["soli"] == 2_475
    assert r["total"] == 468_000 + 47_475


def test_taxable_part_is_never_more_than_the_subsidy():
    r = calculate("2027", people=1, lunches=1, price=300, subsidy=200)
    assert r["taxable_per_lunch"] == 200


def test_one_cent_over_the_limit_gives_no_total():
    assert calculate("2027", 10, 15, 1500, 780)["status"] == "no_tax"
    over = calculate("2027", 10, 15, 1500, 781)
    assert over["status"] == "over_limit"
    assert "total" not in over


def test_subsidy_up_to_the_free_border_costs_no_tax_and_one_cent_more_does():
    border = calculate("2027", 40, 15, 950, 0)["tax_free_up_to"]
    assert border == 480
    assert calculate("2027", 40, 15, 950, border)["status"] == "no_tax"
    assert calculate("2027", 40, 15, 950, border + 1)["status"] == "flat_tax"


def test_absence_records_from_the_sixteenth_lunch():
    assert not calculate("2027", 1, 15, 950, 480)["absence_records"]
    assert calculate("2027", 1, 16, 950, 480)["absence_records"]


def test_subsidy_above_the_price_is_refused():
    with pytest.raises(ValueError):
        calculate("2027", 1, 1, 500, 501)
