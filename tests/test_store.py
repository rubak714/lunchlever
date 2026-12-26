from lunchlever.store import connect, insert

LEAD = {
    "created": "2026-12-01",
    "email": "a@one.example",
    "company": "One",
    "city": "Berlin",
    "people": 30,
    "lang": "de",
    "role": "hr",
    "start": "now",
    "consent": 1,
    "ad_id": "x",
    "tier": "A",
    "meeting_on": "",
}


def test_a_person_counts_once_and_test_entries_never():
    db = connect()
    insert(db, "leads", [LEAD, LEAD | {"created": "2026-12-02"}])
    insert(db, "leads", [LEAD | {"email": "me@test.example"}])
    assert [r["created"] for r in db.execute("SELECT * FROM people_leads")] == ["2026-12-01"]


def test_the_file_survives_a_second_start(tmp_path):
    path = str(tmp_path / "a.db")
    db = connect(path)
    insert(db, "leads", [LEAD])
    db.commit()
    db.close()
    assert connect(path).execute("SELECT count(*) FROM leads").fetchone()[0] == 1
