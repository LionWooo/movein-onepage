"""Flask API tests for Move-In One-Page."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from movein.app import app  # noqa: E402

MOVE = "2027-01-10"
TODAY = "2026-12-21"
PROFILE = {"tenure": "rent", "children": "elementary", "vehicle": True, "license": True, "pet": False, "business": False}


class TestApp(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_health(self):
        j = self.c.get("/api/health").get_json()
        self.assertTrue(j["ok"])
        self.assertEqual(j["tasks"], 13)

    def test_index_and_tasks_json(self):
        r = self.c.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Move-In One-Page", r.data)
        j = self.c.get("/tasks.json").get_json()
        self.assertEqual(len(j["tasks"]), 13)

    def test_plan_ok(self):
        r = self.c.post("/api/plan", json={"profile": PROFILE, "move_date": MOVE, "today": TODAY})
        self.assertEqual(r.status_code, 200)
        j = r.get_json()
        self.assertTrue(j["ok"])
        plan = j["plan"]
        self.assertEqual(plan["move_date"], MOVE)
        self.assertEqual(plan["d_day"], 20)
        ids = {it["id"] for it in plan["items"]}
        self.assertIn("child-school", ids)
        self.assertIn("car-address", ids)
        self.assertEqual(sum(plan["counts"].values()), len(plan["items"]))

    def test_plan_rejects_bad_input(self):
        r = self.c.post("/api/plan", json={"profile": PROFILE})
        self.assertEqual(r.status_code, 400)
        r = self.c.post("/api/plan", json={"profile": {"tenure": "boat"}, "move_date": MOVE})
        self.assertEqual(r.status_code, 400)
        r = self.c.post("/api/plan", json={"profile": PROFILE, "move_date": "nope"})
        self.assertEqual(r.status_code, 400)

    def test_explain_fallback_rules(self):
        r = self.c.post("/api/explain", json={"profile": PROFILE, "move_date": MOVE, "today": TODAY,
                                               "task_id": "move-in-report", "lang": "en"})
        self.assertEqual(r.status_code, 200)
        j = r.get_json()
        self.assertTrue(j["ok"])
        self.assertEqual(j["source"], "rules")
        self.assertIn("14 days", j["text"])

    def test_explain_unknown_task_404(self):
        r = self.c.post("/api/explain", json={"profile": {"tenure": "own"}, "move_date": MOVE,
                                               "today": TODAY, "task_id": "confirm-date"})
        self.assertEqual(r.status_code, 404)

    def test_ics_download(self):
        r = self.c.post("/api/ics", json={"profile": PROFILE, "move_date": MOVE, "today": TODAY})
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/calendar", r.headers["Content-Type"])
        self.assertIn("attachment", r.headers["Content-Disposition"])
        self.assertIn(b"BEGIN:VCALENDAR", r.data)


if __name__ == "__main__":
    unittest.main()
