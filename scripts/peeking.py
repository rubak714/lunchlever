"""What happens if I look at an experiment every week and stop at the first good number?

Both ads are exactly equally good in the first line, so every "scale" there is a mistake.
"""

import random

from lunchlever.sample import poisson
from lunchlever.stats import needed_wins, results_needed

RUNS = 20_000
WEEKS = 10


def run(rng: random.Random, weekly: float, cheaper_by: float) -> tuple[bool, bool]:
    """Return: scaled when judged once at the end, scaled when judged every week."""
    variant = control = 0
    peeked = False
    for _ in range(WEEKS):
        control += poisson(rng, weekly)
        variant += poisson(rng, weekly / (1 - cheaper_by))
        good = variant >= needed_wins(variant + control)
        peeked = peeked or good
    return good, peeked


def rates(cheaper_by: float, runs: int = RUNS) -> tuple[float, float]:
    # The budget is planned to find an ad that is 30 percent cheaper.
    weekly = results_needed(0.3) * 0.7 / 1.7 / WEEKS
    rng = random.Random(1)
    outcomes = [run(rng, weekly, cheaper_by) for _ in range(runs)]
    return tuple(sum(o[i] for o in outcomes) / runs for i in (0, 1))


if __name__ == "__main__":
    print(f"{RUNS:,} invented experiments of {WEEKS} weeks\n")
    print(f"{'':30}{'judged once':>14}{'every week':>14}")
    for label, cheaper_by in (("no difference, but scaled", 0.0), ("30 % cheaper, and found", 0.3)):
        once, weekly = rates(cheaper_by)
        print(f"{label:30}{once:>14.1%}{weekly:>14.1%}")
