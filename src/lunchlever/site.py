"""Write the public pages to docs/. They are plain files, so GitHub Pages can show them."""

from contextlib import closing
from math import ceil
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

from . import ads, catalogue, evaluate, experiments, pipeline, report, stats, store, tax

BLUE, ORANGE, INK, LINE = "#257de0", "#f47230", "#12243d", "#cfdcec"
# Results of scripts/peeking.py. A test runs it again and compares.
PEEKING = {"Judged once, at the end": 0.043, "Looked at every week": 0.137}

WORDS = {
    "en": {
        "title": "Lunch subsidy calculator",
        "description": "What a daily lunch subsidy costs an employer in Germany.",
        "h1": "What does a lunch subsidy cost your company?",
        "lead": "Pull the lever. The receipt shows the monthly cost for an employer in Germany, "
        "with flat tax and official sources.",
        "noscript": "The calculator needs JavaScript. It runs in your browser only.",
        "people": "People",
        "lunches": "Lunches per person and month",
        "price": "Price of a lunch in €",
        "lever": "Your subsidy per lunch",
        "zone_free": "No flat tax",
        "zone_tax": "Flat tax on a part",
        "zone_over": "Counts as salary",
        "year": "Year",
        "receipt": "Monthly cost",
        "good": "Good to know",
        "limits": "This is a simplified calculation and not tax advice. Church tax is not "
        "included. It assumes that the employer pays the flat tax.",
        "sources": "Sources",
        "checked": "Checked on",
        "footer": "A portfolio project by Rubaiya Kabir Pranti, not connected to any lunch "
        "company. Your numbers stay in this browser.",
    },
    "de": {
        "title": "Rechner für den Essenszuschuss",
        "description": "Was ein täglicher Essenszuschuss den Arbeitgeber kostet.",
        "h1": "Was kostet ein Essenszuschuss Ihre Firma?",
        "lead": "Ziehen Sie am Hebel. Der Bon zeigt die Kosten pro Monat für den Arbeitgeber, "
        "mit Pauschalsteuer und amtlichen Quellen.",
        "noscript": "Der Rechner braucht JavaScript. Er läuft nur in Ihrem Browser.",
        "people": "Personen",
        "lunches": "Mittagessen pro Person und Monat",
        "price": "Preis pro Essen in €",
        "lever": "Ihr Zuschuss pro Essen",
        "zone_free": "Keine Pauschalsteuer",
        "zone_tax": "Pauschalsteuer auf einen Teil",
        "zone_over": "Zählt als Gehalt",
        "year": "Jahr",
        "receipt": "Kosten pro Monat",
        "good": "Gut zu wissen",
        "limits": "Das ist eine vereinfachte Rechnung und keine Steuerberatung. Kirchensteuer ist "
        "nicht enthalten. Angenommen ist, dass der Arbeitgeber die Pauschalsteuer zahlt.",
        "sources": "Quellen",
        "checked": "Geprüft am",
        "footer": "Ein Portfolio-Projekt von Rubaiya Kabir Pranti, ohne Verbindung zu einem "
        "Anbieter von Mittagessen. Ihre Zahlen bleiben in diesem Browser.",
    },
}
SCRIPT_WORDS = {
    "en": {
        "no_tax": "No flat tax: your employees pay enough themselves.",
        "flat_tax": "A part is taxed at a flat rate. Up to {free} there would be no flat tax.",
        "over_limit": "Above {limit} the whole subsidy counts as salary.",
        "employee": "Employee pays per lunch",
        "meals": "Lunches",
        "subsidy": "Subsidy",
        "tax": "Flat tax",
        "soli": "Solidarity surcharge",
        "total": "Total",
        "salary": "as salary",
        "payroll": "ask payroll",
        "records": "With more than 15 subsidies a month, you need to record absent days.",
        "no_records": "With up to 15 subsidies a month, you need no record of absent days, as "
        "long as your staff are on business trips for no more than 3 days a month on average.",
    },
    "de": {
        "no_tax": "Keine Pauschalsteuer: Ihre Mitarbeitenden zahlen selbst genug dazu.",
        "flat_tax": "Ein Teil wird pauschal versteuert. Bis {free} fiele keine Pauschalsteuer an.",
        "over_limit": "Über {limit} zählt der ganze Zuschuss als Gehalt.",
        "employee": "Eigenanteil pro Essen",
        "meals": "Mittagessen",
        "subsidy": "Zuschuss",
        "tax": "Pauschalsteuer",
        "soli": "Solidaritätszuschlag",
        "total": "Summe",
        "salary": "als Gehalt",
        "payroll": "Lohnbüro fragen",
        "records": "Bei mehr als 15 Zuschüssen im Monat müssen Sie Abwesenheitstage festhalten.",
        "no_records": "Bei bis zu 15 Zuschüssen im Monat müssen Sie keine Abwesenheitstage "
        "festhalten, solange Ihre Beschäftigten im Schnitt höchstens 3 Tage im Monat auf "
        "Dienstreise sind.",
    },
}


def svg(width: int, height: int, label: str, parts: list[str]) -> Markup:
    # Everything a caller puts into `parts` is a number or went through escape().
    return Markup(  # noqa: S704
        f'<svg viewBox="0 0 {width} {height}" role="group" aria-label="{escape(label)}">'
        f"{''.join(parts)}</svg>"
    )


def words_at(x: float, y: float, words: str, anchor: str = "start", strong: bool = False) -> str:
    kind = ' class="v"' if strong else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{kind}>{escape(words)}</text>'


def hit(x: float, y: float, w: float, h: float, tip: str) -> str:
    return (
        f'<rect class="hit" tabindex="0" role="img" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" '
        f'height="{h:.1f}" data-tip="{escape(tip)}" aria-label="{escape(tip)}"/>'
    )


def bars(rows: list[tuple], label: str, colour: str = BLUE, left: int = 170) -> Markup:
    """Horizontal bars. A row is (name, value, text) or (name, value, text, mark)."""
    width, step = 640, 46
    top = max(max(r[1], r[-1] if len(r) > 3 else 0) for r in rows)
    scale = (width - left - 80) / top
    parts = []
    for i, (name, value, shown, *mark) in enumerate(rows):
        y, w = i * step + 8, value * scale
        parts.append(words_at(left - 12, y + 19, name, "end"))
        parts.append(
            f'<path d="M{left} {y}h{w - 4:.1f}q4 0 4 4v20q0 4 -4 4h{4 - w:.1f}z" fill="{colour}"/>'
        )
        end = left + max(value, *mark) * scale if mark else left + w
        if mark:
            x = left + mark[0] * scale
            parts.append(f'<rect x="{x:.1f}" y="{y - 5}" width="3" height="38" fill="{INK}"/>')
        parts.append(words_at(end + 10, y + 19, shown, strong=True))
        parts.append(hit(0, y - 6, width, step - 6, f"{name}: {shown}"))
    return svg(width, len(rows) * step, label, parts)


def lines(weeks: list[str], series: dict[str, list[float]]) -> Markup:
    """One line per channel, one axis, both names at the end of their line."""
    width, height, left, right, foot = 640, 280, 46, 84, 30
    top = ceil(max(max(v) for v in series.values()) / 50) * 50
    gap = (width - left - right) / (len(weeks) - 1)

    def y(value: float) -> float:
        return 12 + (height - foot - 12) * (1 - value / top)

    parts = []
    for value in range(0, top + 1, 50):
        parts.append(f'<path d="M{left} {y(value):.1f}H{width - right}" stroke="{LINE}"/>')
        parts.append(words_at(left - 8, y(value) + 4, f"€{value}", "end"))
    for i in range(0, len(weeks), 3):
        parts.append(words_at(left + i * gap, height - 8, weeks[i][5:], "middle"))
    ends = {name: y(values[-1]) for name, values in series.items()}
    lower = max(ends, key=ends.get)
    crowded = max(ends.values()) - min(ends.values()) < 18
    for (name, values), colour in zip(series.items(), (BLUE, ORANGE), strict=True):
        points = [(left + i * gap, y(v)) for i, v in enumerate(values)]
        path = " ".join(f"{a:.1f},{b:.1f}" for a, b in points)
        parts.append(
            f'<polyline points="{path}" fill="none" stroke="{colour}" stroke-width="2.5"/>'
        )
        parts += [
            f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{colour}" stroke="#fff"/>'
            for a, b in points
        ]
        shift = (10 if name == lower else -8) if crowded else 0
        parts.append(words_at(width - right + 10, ends[name] + 4 + shift, name, strong=True))
    for i, week in enumerate(weeks):
        tip = "\n".join([f"Week of {week}", *(f"{n}: €{v[i]:.0f}" for n, v in series.items())])
        parts.append(hit(left + (i - 0.5) * gap, 0, gap, height - foot, tip))
    return svg(width, height, "Cost per qualified lead by week", parts)


def trend_chart(rows: list[dict]) -> dict:
    weeks = sorted({r["week"] for r in rows})
    series = {
        name: [r["spend"] / r["qualified"] / 100 for r in rows if r["channel"] == name]
        for name in ("LinkedIn", "Meta")
    }
    table = [[w, *(f"€{v[i]:.0f}" for v in series.values())] for i, w in enumerate(weeks)]
    return {"svg": lines(weeks, series), "rows": table}


def pace_chart(rows: list[dict]) -> dict:
    def money(cents: int) -> str:
        return f"€{cents / 100:,.0f}"

    data = [(r["channel"], r["spent"], money(r["spent"]), r["expected"]) for r in rows]
    table = [
        [r["channel"], money(r["spent"]), money(r["expected"]), money(r["planned"])] for r in rows
    ]
    return {"svg": bars(data, "Budget spent this month", left=90), "rows": table}


def budget_chart() -> dict:
    data, table = [], []
    for percent in (50, 40, 30, 20, 15):
        results, cents = stats.budget_needed(6_000, percent / 100)
        shown = f"€{cents / 100:,.0f}"
        data.append((f"{percent} percent cheaper", cents, shown))
        table.append([f"{percent} percent", results, shown])
    return {"svg": bars(data, "Budget needed to find a difference"), "rows": table}


def results_picture(root: Path) -> str:
    """The evaluation as a picture for the README: first run and after one round of fixes."""
    runs = [
        evaluate.saved(root / "evals" / "results" / f"rules-{name}.json")
        for name in ("first-run", "after-one-round")
    ]
    rows = [
        ("Team size", *(r["facts"]["company_size"]["right"] / r["cases"] for r in runs)),
        ("Place", *(r["facts"]["location"]["right"] / r["cases"] for r in runs)),
        ("Days a week", *(r["facts"]["days_per_week"]["right"] / r["cases"] for r in runs)),
        ("Diets", *(r["facts"]["diets"]["right"] / r["cases"] for r in runs)),
        (
            "Fitting product",
            *(hits / of for hits, of in (r["right_product_in_top_3"] for r in runs)),
        ),
    ]
    left, full = 170, 560
    parts = [
        '<rect width="840" height="370" rx="14" fill="#fff" stroke="#cfdcec"/>',
        '<text x="24" y="36" font-size="18" font-weight="700" fill="#12243d">'
        "How often the rules were right</text>",
        f'<rect x="24" y="52" width="14" height="14" rx="3" fill="{ORANGE}"/>',
        '<text x="46" y="64" font-size="14" fill="#4b5d78">first run</text>',
        f'<rect x="124" y="52" width="14" height="14" rx="3" fill="{BLUE}"/>',
        '<text x="146" y="64" font-size="14" fill="#4b5d78">after one round of fixes</text>',
    ]
    for i, (name, *shares) in enumerate(rows):
        y = 88 + i * 54
        parts.append(
            f'<text x="{left - 14}" y="{y + 25}" font-size="15" fill="#12243d" '
            f'text-anchor="end">{name}</text>'
        )
        for k, (share, colour) in enumerate(zip(shares, (ORANGE, BLUE), strict=True)):
            top, width = y + k * 21, share * full
            parts.append(
                f'<rect x="{left}" y="{top}" width="{width:.1f}" height="19" rx="4" '
                f'fill="{colour}"/><text x="{left + width + 10:.1f}" y="{top + 15}" '
                f'font-size="14" font-weight="700" fill="#12243d">{share:.0%}</text>'
            )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 370" '
        'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" '
        f'aria-label="How often the rules were right">{"".join(parts)}</svg>\n'
    )


def build(out: Path, root: Path) -> list[Path]:
    env = Environment(
        loader=FileSystemLoader(Path(__file__).parent / "templates"),
        autoescape=select_autoescape(),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.policies["json.dumps_kwargs"] = {"ensure_ascii": False, "sort_keys": True}
    written = []

    def page(name: str, template: str, title: str, description: str, lang="en", **values) -> None:
        text = env.get_template(f"site/{template}.html").render(
            page=name,
            root="../" * name.count("/"),
            title=title,
            description=description,
            lang=lang,
            **values,
        )
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text + "\n", encoding="utf-8")
        written.append(target)

    message = "Our team of 80 in Bonn needs lunch three days a week; can you quote vegetarian "
    message += "options?"
    page(
        "index.html",
        "index",
        "A growth workbench for an invented lunch supplier",
        "Enquiries with sources, a subsidy calculator, a weekly report and planned experiments.",
        message=message,
        demo=pipeline.process(message),
        products=catalogue.products(),
    )
    for lang, words in WORDS.items():
        page(
            f"{lang}/index.html",
            "calculator",
            words["title"],
            words["description"],
            lang,
            t=words,
            facts=tax.FACTS,
            data={"facts": tax.FACTS, "words": SCRIPT_WORDS[lang], "lang": lang},
        )
    with closing(store.connect()) as db:
        store.load(db, root / "data" / "sample")
        week = report.build(db, experiments.read(root / "experiments"), report.last_full_week(db))
    page(
        "report.html",
        "report",
        "Weekly report",
        "Spend, leads, cities and warnings of one sample week.",
        week=week,
        alerts=report.alerts(week),
        price=report.price,
        trend=trend_chart(week["trend"]),
        pace=pace_chart(week["pace"]),
    )
    peeking = [(name, share, f"{share:.1%}") for name, share in PEEKING.items()]
    page(
        "experiments.html",
        "experiments",
        "Experiments",
        "Hypothesis, setup, budget and verdict of each sample experiment.",
        results=[
            r | {"sentence": report.verdict(r).split(". ", 1)[1]} for r in week["experiments"]
        ],
        budget=budget_chart(),
        peeking={"svg": bars(peeking, "Wrong verdicts with two equal ads", ORANGE)},
    )
    page(
        "ads.html",
        "ads",
        "Ad drafts",
        "Ad drafts in German and English, checked by rules.",
        ads=ads.review(ads.read(root / "ads" / "variants.json")),
    )
    picture = out / "images" / "results.svg"
    picture.parent.mkdir(exist_ok=True)
    picture.write_text(results_picture(root), encoding="utf-8")
    return written
