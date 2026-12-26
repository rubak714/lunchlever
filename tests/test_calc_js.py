"""The page and the Python code must never disagree about money."""

import json
import shutil
import subprocess
from itertools import product
from pathlib import Path

import pytest

from lunchlever.tax import FACTS, calculate

CALC = Path(__file__).parent.parent / "docs" / "assets" / "calc.js"
RUN = """
const { calculate } = require(process.argv[1]);
const { facts, cases } = JSON.parse(require("fs").readFileSync(0, "utf8"));
console.log(JSON.stringify(cases.map((c) => calculate(facts, ...c))));
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_both_calculations_agree_to_the_cent():
    cases = [
        case
        for case in product(
            ("2026", "2027"),
            (1, 7, 40, 19_999),
            (1, 15, 16, 23),
            (100, 469, 470, 471, 950, 1100, 1250),
            (0, 1, 299, 480, 630, 767, 768, 780, 781, 950),
        )
        if case[4] <= case[3]
    ]
    done = subprocess.run(
        ["node", "-e", RUN, str(CALC)],
        input=json.dumps({"facts": FACTS, "cases": cases}),
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(done.stdout) == [calculate(*case) for case in cases]
    assert len(cases) > 1_000
