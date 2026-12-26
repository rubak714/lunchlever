"""Ask Claude for ad variants. The rules in ads.py decide what may stay."""

from typing import Literal

import anthropic
from pydantic import BaseModel

from . import ads
from .tax import FACTS, limit

MODEL = "claude-opus-5-6"
PERSONAS = {
    "office": "office manager who organises lunch and is tired of lists and special wishes",
    "hr": "HR lead who looks for a benefit that people really use",
    "finance": "finance lead who wants a predictable cost and a source for every number",
}


class Ad(BaseModel):
    persona: Literal["office", "hr", "finance"]
    angle: Literal["number", "question", "lever"]
    headline: str
    text: str


class Batch(BaseModel):
    ads: list[Ad]


def prompt(platform: str, lang: str, count: int) -> str:
    year = FACTS["default_year"]
    value, top = FACTS["meal_value_cents"][year] / 100, limit(year) / 100
    lengths = ads.LIMITS[platform]
    people = "\n".join(f"- {key}: {text}" for key, text in PERSONAS.items())
    return f"""Write {count} {platform} ads in {"German (Sie)" if lang == "de" else "English"}.

They lead to a free lunch cost calculator for companies in Germany. It asks for team size, lunch
price and subsidy, and shows the monthly cost including flat tax, with official sources. There is
no sign-up.

Readers:
{people}

Angles: "number" opens with a fact, "question" opens with a question from the reader's day, "lever"
shows how the employee's own share changes the tax.

Facts you may use for {year}. Use no other number:
- A lunch has an official value of {value:.2f} euros.
- A daily subsidy of up to {top:.2f} euros counts as a meal. Above that it counts as salary.
- If the employee pays at least {value:.2f} euros, the subsidy needs no flat tax. Otherwise the
  missing part is taxed at a flat {FACTS["flat_tax_percent"]} percent, paid by the employer.

Headline: at most {lengths["headline"]} characters. Text: at most {lengths["text"]} characters.
Write prices as {"4,70 €" if lang == "de" else "€4.70"}.
Do not call the subsidy tax-free, do not promise a result, and invent no customers. Make the ads
differ in their idea and not only in their words. Spread them over all readers and angles."""


def ask(client: anthropic.Anthropic, text: str) -> list[Ad]:
    answer = client.messages.parse(
        model=MODEL,
        max_tokens=16_000,
        output_config={"effort": "medium"},
        messages=[{"role": "user", "content": text}],
        output_format=Batch,
    )
    if answer.stop_reason != "end_turn":
        raise RuntimeError(f"Claude gave no usable answer: {answer.stop_reason}")
    return answer.parsed_output.ads


def write(client: anthropic.Anthropic, platform: str, lang: str, count: int) -> list[dict]:
    """Write, check, and let Claude repair the refused ones once. What still fails is marked."""

    def reviewed(batch: list[Ad]) -> list[dict]:
        prefix = f"{'li' if platform == 'LinkedIn' else 'meta'}-{lang}-new"
        return ads.review(
            [
                {"id": f"{prefix}-{i:02}", "platform": platform, "lang": lang, **ad.model_dump()}
                for i, ad in enumerate(batch, 1)
            ]
        )

    task = prompt(platform, lang, count)
    batch = ask(client, task)
    refused = [(i, ad) for i, ad in enumerate(reviewed(batch)) if ad["problems"]]
    if refused:
        notes = "\n".join(
            f"{n}. {ad['headline']} | {ad['text']}\n   Problems: {'; '.join(ad['problems'])}"
            for n, (_, ad) in enumerate(refused, 1)
        )
        better = ask(
            client,
            f"{task}\n\nThese {len(refused)} ads were refused. Write a better version of each, in "
            f"the same order, and nothing else:\n{notes}",
        )
        for (i, _), ad in zip(refused, better, strict=False):
            batch[i] = ad
    return reviewed(batch)
