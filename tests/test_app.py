import pytest

from lunchlever.app import create_app

LEAD = {
    "email": "kim@firma.example",
    "company": "Firma",
    "city": "Berlin",
    "people": 60,
    "lunches": 15,
    "price": 1100,
    "subsidy": 780,
    "lang": "en",
    "role": "hr",
    "start": "now",
    "consent": False,
}


@pytest.fixture
def client(tmp_path):
    return create_app(str(tmp_path / "test.db")).test_client()


def send(client, **data):
    return client.post("/api/enquiries", json=data)


def test_the_whole_path(client):
    row = send(client, id="e-1", message="Vegan lunch for a team of 30 in Dresden, please").json
    assert row["state"] == "waiting"
    assert "P-04" in row["result"]["draft"]
    url = "/api/enquiries/e-1/decision"
    assert client.post(url, json={"decision": "approved", "reason": "fits"}).status_code == 200
    page = client.get("/enquiries/e-1").text
    assert "approved" in page
    assert "Dresden" in page
    assert client.post(url, json={"decision": "rejected", "reason": "x"}).status_code == 409


def test_bad_requests_get_a_reason(client):
    assert send(client, id="e-1", message=" ").json["error"].startswith("message")
    assert send(client, id=7, message="hi").status_code == 400
    assert client.post("/api/enquiries", json=["e-1"]).status_code == 400
    assert client.post("/api/enquiries", data={"id": "e-1"}).status_code == 415
    bad = client.post("/api/enquiries/S-01/decision", json={"decision": "send", "reason": "x"})
    assert bad.status_code == 400
    assert client.get("/enquiries/none").status_code == 404


def test_same_id_other_text_is_a_conflict(client):
    send(client, id="e-1", message="one")
    assert send(client, id="e-1", message="two").status_code == 409


def test_html_in_a_message_is_shown_as_text(client):
    send(client, id="e-1", message="<script>alert(1)</script> lunch in Bonn")
    for page in ("/", "/enquiries/e-1"):
        assert "<script>alert(1)" not in client.get(page).text


def test_a_lead_is_scored_and_gets_no_draft_without_consent(client):
    answer = client.post("/api/leads", json=LEAD).json
    assert (answer["tier"], answer["drafts"]) == ("A", [])
    assert "consent" not in client.post("/api/leads", json={}).json["error"]
    assert len(client.post("/api/leads", json=LEAD | {"consent": True}).json["drafts"]) == 2


def test_the_report_says_that_it_is_a_sample(client):
    answer = client.get("/api/report").json
    assert answer["sample"] is True
    assert answer["text"].startswith("# Week of 2026-12-14")


def test_health_and_samples_survive_a_restart(tmp_path):
    for _ in range(2):
        client = create_app(str(tmp_path / "same.db")).test_client()
        assert client.get("/health").json == {"ok": True, "waiting": 6}
