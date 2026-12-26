"""Claude is replaced by a stand-in here, so these tests need no key and cost nothing."""

from types import SimpleNamespace

import pytest

anthropic = pytest.importorskip("anthropic")

import httpx  # noqa: E402

from lunchlever import reader  # noqa: E402
from lunchlever.pipeline import process  # noqa: E402

TEXT = "We moved to Bonn. Eighty of us, 80 on a full day, want lunch."
NOTHING = dict.fromkeys(("company_size", "location", "request", "days_per_week", "diets"))


def client(answer, stop_reason="end_turn"):
    def parse(**request):
        if isinstance(answer, Exception):
            raise answer
        assert TEXT in request["messages"][0]["content"]
        return SimpleNamespace(stop_reason=stop_reason, parsed_output=answer)

    return SimpleNamespace(messages=SimpleNamespace(parse=parse))


def test_facts_arrive_with_their_quotes():
    facts = reader.Facts(**NOTHING | {"location": {"value": "Bonn", "quote": "moved to Bonn"}})
    result = process(TEXT, read=reader.with_fallback(client(facts)))
    assert result["reader"] == "claude"
    assert result["facts"]["location"]["value"] == "Bonn"


def test_a_quote_that_claude_made_up_is_dropped():
    facts = reader.Facts(**NOTHING | {"location": {"value": "Bonn", "quote": "office in Bonn"}})
    result = process(TEXT, read=reader.with_fallback(client(facts)))
    assert result["facts"]["location"] is None
    assert result["dropped"] == ["location: the quote is not in the message"]


@pytest.mark.parametrize(
    ("broken", "name"),
    [
        (
            client(anthropic.APIConnectionError(request=httpx.Request("POST", "http://x"))),
            "APIConnectionError",
        ),
        (client(None, stop_reason="refusal"), "ValueError"),
    ],
)
def test_without_a_usable_answer_the_rules_take_over_and_say_so(broken, name):
    result = process(TEXT, read=reader.with_fallback(broken))
    assert result["reader"] == f"rules, because of {name}"
