"""Move-In One-Page Flask app.  Run:  python3 -m movein.app  → http://127.0.0.1:5000"""

from __future__ import annotations

import os
from datetime import date
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_file

from . import engine, explain as explain_mod
from .tasks import TASKS

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"

app = Flask(__name__)


@app.get("/")
def index():
    return send_file(WEB_DIR / "index.html")


@app.get("/tasks.json")
def tasks_json():
    return send_file(WEB_DIR / "tasks.json")


@app.get("/api/health")
def health():
    return jsonify(ok=True, tasks=len(TASKS), today=engine.today_kst().isoformat())


@app.get("/api/catalog")
def catalog():
    return jsonify(ok=True, tasks=TASKS, today=engine.today_kst().isoformat(),
                   default_profile=engine.DEFAULT_PROFILE)


def _plan_from_body(body: dict) -> dict:
    profile = body.get("profile") or {}
    move_date = body.get("move_date")
    if not move_date:
        raise ValueError("move_date is required (YYYY-MM-DD)")
    return engine.build_plan(profile, move_date, body.get("today") or None)


@app.post("/api/plan")
def plan():
    body = request.get_json(silent=True) or {}
    try:
        out = _plan_from_body(body)
    except (ValueError, TypeError) as exc:
        return jsonify(ok=False, error=str(exc)), 400
    return jsonify(ok=True, plan=out)


@app.post("/api/explain")
def explain_api():
    body = request.get_json(silent=True) or {}
    try:
        out = _plan_from_body(body)
    except (ValueError, TypeError) as exc:
        return jsonify(ok=False, error=str(exc)), 400
    task_id = body.get("task_id")
    item = next((it for it in out["items"] if it["id"] == task_id), None)
    if item is None:
        return jsonify(ok=False, error="task not in this household's plan"), 404
    lang = body.get("lang") or "ko"
    res = explain_mod.explain(task_id, out["profile"], lang, item)
    return jsonify(ok=True, source=res["source"], text=res["text"])


@app.post("/api/ics")
def ics():
    body = request.get_json(silent=True) or {}
    try:
        out = _plan_from_body(body)
    except (ValueError, TypeError) as exc:
        return jsonify(ok=False, error=str(exc)), 400
    data = engine.build_ics(out)
    return Response(data, mimetype="text/calendar; charset=utf-8", headers={
        "Content-Disposition": 'attachment; filename="movein-onepage.ics"',
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
