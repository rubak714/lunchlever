from math import comb

import pytest

from lunchlever.stats import budget_needed, needed_wins, p_value, results_needed


def test_p_value_is_the_exact_coin_calculation():
    assert p_value(8, 2) == pytest.approx((comb(10, 8) + comb(10, 9) + 1) / 1024)
    assert p_value(0, 5) == 1.0


def test_unequal_spend_is_fair():
    # The variant had twice the money, so twice the leads prove nothing.
    assert p_value(40, 20, variant_share=2 / 3) > 0.4
    assert p_value(40, 20) < 0.01


def test_needed_wins_is_the_border():
    k = needed_wins(100)
    assert p_value(k, 100 - k) <= 0.05 < p_value(k - 1, 101 - k)


def test_smaller_differences_need_much_more_money():
    results, budget = budget_needed(6_000, 0.3)
    assert results == results_needed(0.3)
    assert budget_needed(6_000, 0.15)[1] > 3 * budget
    # Checked the other way round: this budget buys that many results.
    half = budget / 2
    assert half / 6_000 + half / (6_000 * 0.7) == pytest.approx(results, abs=0.01)
