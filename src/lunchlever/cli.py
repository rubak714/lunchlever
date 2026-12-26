"""The lunchlever command."""

import argparse
import json
import sys
from contextlib import closing
from datetime import date
from pathlib import Path

from . import ads, evaluate, experiments, pipeline, report, site, stats, store
from .app import ROOT, SAMPLE, create_app


def claude():
    """Costs money, so it only runs when somebody asks for it by name."""
    try:
        import anthropic
    except ImportError:
        sys.exit("Claude needs the extra: uv sync --extra ai")
    return anthropic.Anthropic()


def reader(name: str):
    if name == "rules":
        return pipeline.rules
    client = claude()
    from .reader import with_fallback

    return with_fallback(client)


def serve(args) -> None:
    app = create_app(args.db, read=reader(args.reader))
    app.run(host=args.host, port=args.port)


def weekly(args) -> None:
    with closing(store.connect()) as db:
        store.load(db, args.data)
        monday = args.week or report.last_full_week(db)
        print(report.markdown(report.build(db, experiments.read(ROOT / "experiments"), monday)))


def pages(args) -> None:
    print(f"{len(site.build(ROOT / 'docs', ROOT))} pages written to docs/")


def plan(args) -> None:
    results, budget = stats.budget_needed(round(args.cost * 100), args.cheaper / 100)
    print(
        f"To see that a result is {args.cheaper} percent cheaper than €{args.cost:g}, plan "
        f"€{budget / 100:,.0f} for both ads together. That buys about {results} results."
    )


def check_ads(args) -> None:
    reviewed = ads.review(ads.read(args.file))
    for ad in reviewed:
        for problem in ad["problems"]:
            print(f"{ad['id']}: {problem}")
    bad = sum(bool(ad["problems"]) for ad in reviewed)
    print(f"{len(reviewed) - bad} of {len(reviewed)} ads pass")
    sys.exit(bool(bad))


def write_ads(args) -> None:
    client = claude()
    from .writer import write

    drafts = write(client, args.platform, args.lang, args.count)
    print(json.dumps(drafts, indent=2, ensure_ascii=False))


def evaluation(args) -> None:
    result = evaluate.run(evaluate.read_cases(args.cases), read=reader(args.reader))
    print(evaluate.table(result))
    if args.save:
        args.save.write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )


def main() -> None:
    parser = argparse.ArgumentParser(prog="lunchlever", description=__doc__)
    commands = parser.add_subparsers(required=True)

    def command(name, run, text):
        sub = commands.add_parser(name, help=text)
        sub.set_defaults(run=run)
        return sub

    readers = {"choices": ("rules", "claude"), "default": "rules"}
    sub = command("serve", serve, "start the enquiry desk")
    sub.add_argument("--db", default="lunchlever.db")
    sub.add_argument("--host", default="127.0.0.1")
    sub.add_argument("--port", type=int, default=7860)
    sub.add_argument("--reader", **readers)
    sub = command("report", weekly, "print the weekly report")
    sub.add_argument("--data", type=Path, default=SAMPLE)
    sub.add_argument("--week", type=date.fromisoformat, help="the Monday, such as 2026-12-14")
    command("site", pages, "write the public pages to docs/")
    sub = command("plan", plan, "how much money an experiment needs")
    sub.add_argument("--cost", type=float, required=True, help="euros per result today")
    sub.add_argument("--cheaper", type=int, required=True, help="percent you want to detect")
    sub = command("check-ads", check_ads, "check the ad drafts against the rules")
    sub.add_argument("--file", type=Path, default=ROOT / "ads" / "variants.json")
    sub = command("write-ads", write_ads, "let Claude write new ad drafts (costs money)")
    sub.add_argument("--platform", choices=tuple(ads.LIMITS), default="LinkedIn")
    sub.add_argument("--lang", choices=("de", "en"), default="de")
    sub.add_argument("--count", type=int, default=6)
    sub = command("eval", evaluation, "test a reader against an answer key")
    sub.add_argument("--cases", type=Path, default=ROOT / "evals" / "cases.jsonl")
    sub.add_argument("--reader", **readers)
    sub.add_argument("--save", type=Path)
    args = parser.parse_args()
    args.run(args)
