"""The review desk and its API. It stores decisions. It has no way to send anything."""

import json
from contextlib import closing
from datetime import date
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_from_directory

from . import catalogue, experiments, leads, pipeline, report, store

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "data" / "sample"


def create_app(database: str, read=pipeline.rules, qualify=pipeline.qualify_lead) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

    def db():
        return closing(store.connect(database))

    with db() as con:
        for item in json.loads((SAMPLE / "enquiries.json").read_text(encoding="utf-8")):
            pipeline.receive(con, item["id"], item["message"], read=pipeline.rules, qualify=qualify)

    def body() -> dict:
        data = request.get_json()  # refuses a plain HTML form, so no other site can press a button
        if not isinstance(data, dict):
            abort(400, "send a JSON object")
        return data

    def text(data: dict, key: str, longest: int) -> str:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > longest:
            abort(400, f"{key}: 1 to {longest} characters")
        return value.strip()

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(415)
    def problem(error):
        return jsonify(error=error.description), error.code

    @app.errorhandler(pipeline.Conflict)
    def conflict(error):
        return jsonify(error=str(error)), 409

    @app.get("/")
    def desk():
        with db() as con:
            ids = [r["id"] for r in con.execute("SELECT id FROM enquiries ORDER BY rowid DESC")]
            rows = [pipeline.get(con, i) for i in ids]
        return render_template("desk.html", rows=rows)

    @app.get("/enquiries/<enquiry_id>")
    def enquiry_page(enquiry_id):
        with db() as con:
            row = pipeline.get(con, enquiry_id) or abort(404, "unknown enquiry")
        return render_template("enquiry.html", row=row, products=catalogue.products())

    @app.post("/api/enquiries")
    def new_enquiry():
        data = body()
        enquiry_id, message = text(data, "id", 40), text(data, "message", pipeline.LONGEST)
        with db() as con:
            return jsonify(pipeline.receive(con, enquiry_id, message, read=read, qualify=qualify))

    @app.post("/api/enquiries/<enquiry_id>/decision")
    def decision(enquiry_id):
        data = body()
        if data.get("decision") not in ("approved", "rejected"):
            abort(400, "decision: approved or rejected")
        with db() as con:
            reason = text(data, "reason", 500)
            return jsonify(pipeline.decide(con, enquiry_id, data["decision"], reason))

    @app.post("/api/leads")
    def new_lead():
        try:
            lead = leads.check(body())
        except ValueError as error:
            abort(400, str(error))
        tier, reasons = leads.score(lead)
        row = lead | {"created": date.today().isoformat(), "tier": tier, "meeting_on": ""}
        with db() as con, con:
            store.insert(con, "leads", [row])
        return jsonify(tier=tier, reasons=reasons, drafts=leads.follow_up(lead))

    @app.get("/api/report")
    def weekly_report():
        with closing(store.connect()) as con:
            store.load(con, SAMPLE)
            week = report.build(
                con, experiments.read(ROOT / "experiments"), report.last_full_week(con)
            )
        return jsonify(
            sample=True, week=week["monday"], alerts=report.alerts(week), text=report.markdown(week)
        )

    @app.get("/health")
    def health():
        with db() as con:
            waiting = con.execute("SELECT COUNT(*) FROM enquiries WHERE state = 'waiting'")
            return jsonify(ok=True, waiting=waiting.fetchone()[0])

    @app.get("/site/")
    @app.get("/site/<path:name>")
    def site(name="index.html"):
        return send_from_directory(ROOT / "docs", name + "index.html" if name[-1] == "/" else name)

    return app
