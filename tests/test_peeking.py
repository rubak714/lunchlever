import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from peeking import rates  # noqa: E402


def test_judging_once_keeps_the_promise_and_peeking_does_not():
    once, weekly = rates(0.0, runs=4_000)
    assert once < 0.06
    assert weekly > 2 * once
