from pathlib import Path

from lunchlever import sample
from lunchlever.store import connect, load

DATA = Path(__file__).parent.parent / "data" / "sample"


def test_the_same_seed_gives_the_same_files(tmp_path):
    sample.write(tmp_path)
    for file in DATA.glob("*.csv"):
        assert file.read_bytes() == (tmp_path / file.name).read_bytes()


def test_nobody_in_the_sample_is_real():
    tables = sample.invent()
    assert all(row["email"].endswith(".example") for row in tables["leads"])


def test_the_sample_contains_the_usual_dirt():
    db = connect()
    load(db, DATA)
    count = lambda text: db.execute(f"SELECT count(*) FROM {text}").fetchone()[0]  # noqa: E731
    assert count("people_leads") < count("leads")
    assert count("leads WHERE ad_id = ''") > 0
    assert count("ads_daily WHERE channel = 'Meta' AND day = '2026-12-16'") == 0
