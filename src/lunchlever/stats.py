"""The two questions behind an experiment: is it cheaper, and how much must we spend to know?"""

from functools import cache
from math import exp, fsum, lgamma, log


def p_value(variant: int, control: int, variant_share: float = 0.5) -> float:
    """How often luck alone gives the variant this many results or more.

    If one euro buys the same number of results in both arms, each result falls to the variant
    with a chance equal to its share of the spend. That is a coin, so the test is exact.
    """
    n = variant + control
    if variant == 0:
        return 1.0
    a, b = log(variant_share), log(1 - variant_share)
    top = lgamma(n + 1)
    return min(
        1.0,
        fsum(
            exp(top - lgamma(k + 1) - lgamma(n - k + 1) + k * a + (n - k) * b)
            for k in range(variant, n + 1)
        ),
    )


@cache
def needed_wins(n: int, alpha: float = 0.05) -> int:
    """The smallest number of the n results that must come from the variant."""
    return next(k for k in range(n // 2, n + 2) if k > n or p_value(k, n - k) <= alpha)


def results_needed(cheaper_by: float, power: float = 0.8) -> int:
    """Results in both arms together, to find a variant that is really `cheaper_by` cheaper."""
    share = 1 / (2 - cheaper_by)
    n = 10
    while p_value(needed_wins(n), n - needed_wins(n), share) < power:
        n += 1
    return n


def budget_needed(cost_per_result: int, cheaper_by: float) -> tuple[int, int]:
    """Results and total budget in cents, split evenly between the two arms."""
    n = results_needed(cheaper_by)
    per_arm = n * cost_per_result * (1 - cheaper_by) / (2 - cheaper_by)
    return n, round(2 * per_arm)
