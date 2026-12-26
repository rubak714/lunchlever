"""Claude is replaced by a stand-in here, so these tests need no key and cost nothing."""

from types import SimpleNamespace

import pytest

pytest.importorskip("anthropic")

from lunchlever import writer  # noqa: E402

GOOD = writer.Ad(persona="hr", angle="number", headline="4,70 € entscheiden", text="Im Rechner.")
OTHER = writer.Ad(persona="office", angle="question", headline="Wer plant?", text="Eine Zahl.")
BAD = GOOD.model_copy(update={"text": "Bis zu 9,99 € am Tag"})


class StandIn:
    """Gives the prepared answers in order and remembers the questions."""

    def __init__(self, *answers, stop_reason="end_turn"):
        self.answers, self.asked, self.stop_reason = list(answers), [], stop_reason
        self.messages = self

    def parse(self, **request):
        self.asked.append(request)
        batch = writer.Batch(ads=self.answers.pop(0))
        return SimpleNamespace(stop_reason=self.stop_reason, parsed_output=batch)


def test_good_ads_need_one_call():
    client = StandIn([GOOD, OTHER])
    result = writer.write(client, "Meta", "de", 2)
    assert len(client.asked) == 1
    assert [ad["problems"] for ad in result] == [[], []]


def test_a_refused_ad_is_repaired_with_the_reason():
    client = StandIn([OTHER, BAD], [GOOD])
    result = writer.write(client, "Meta", "de", 2)
    assert "9,99 is not in the facts" in client.asked[1]["messages"][0]["content"]
    assert result[1]["text"] == "Im Rechner."
    assert result[1]["problems"] == []


def test_a_second_failure_stays_marked():
    result = writer.write(StandIn([BAD], [BAD]), "Meta", "de", 1)
    assert result[0]["problems"] == ["9,99 is not in the facts"]


def test_an_unfinished_answer_is_an_error():
    with pytest.raises(RuntimeError, match="refusal"):
        writer.write(StandIn([GOOD], stop_reason="refusal"), "Meta", "de", 1)


def test_the_prompt_contains_only_known_numbers():
    text = writer.prompt("LinkedIn", "de", 12)
    assert "7.80" in text and "4.70" in text and "7.67" not in text
