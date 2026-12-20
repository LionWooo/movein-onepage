"""Rules-engine tests: dates, applicability, buckets, share state, ICS."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from movein import engine  # noqa: E402
from movein.tasks import TASKS  # noqa: E402

MOVE = "2027-01-10"
TODAY = "2026-12-21"


def ids(plan):
    return [it["id"] for it in plan["items"]]


class TestApplicability(unittest.TestCase):
    def test_default_rent_household(self):
        plan = engine.build_plan({"tenure": "rent", "children": "none"}, MOVE, TODAY)
        got = set(ids(plan))
        self.assertEqual(got, {
            "confirm-date", "move-in-report", "meter-photos", "utilities", "internet-tv",
            "bank-card-insurance", "health-insurance", "local-tax",
        })
        self.assertNotIn("child-school", got)
        self.assertNotIn("car-address", got)
        self.assertNotIn("pet-registration", got)
        self.assertNotIn("business-address", got)
        self.assertNotIn("driver-license", got)

    def test_own_has_no_lease_stamp(self):
        plan = engine.build_plan({"tenure": "own"}, MOVE, TODAY)
        self.assertNotIn("confirm-date", ids(plan))
        self.assertIn("move-in-report", ids(plan))

    def test_jeonse_solo_license(self):
        plan = engine.build_plan({"tenure": "jeonse", "license": True}, MOVE, TODAY)
        self.assertIn("confirm-date", ids(plan))
        lic = next(it for it in plan["items"] if it["id"] == "driver-license")
        self.assertIsNone(lic["due_date"])
        self.assertEqual(lic["bucket"], "anytime")

    def test_family_with_car_and_child(self):
        plan = engine.build_plan({"tenure": "rent", "children": "elementary", "vehicle": True, "license": True}, MOVE, TODAY)
        by = {it["id"]: it for it in plan["items"]}
        self.assertEqual(by["child-school"]["due_date"], "2027-01-24")
        self.assertEqual(by["car-address"]["due_date"], "2027-02-09")
        self.assertEqual(by["car-address"]["days_left"], 50)
        self.assertTrue(by["car-address"]["legal"])

    def test_pet_and_business(self):
        plan = engine.build_plan({"tenure": "own", "pet": True, "business": True}, MOVE, TODAY)
        by = {it["id"]: it for it in plan["items"]}
        self.assertEqual(by["pet-registration"]["due_date"], "2027-02-09")
        self.assertEqual(by["business-address"]["due_date"], "2027-02-09")


class TestDatesAndBuckets(unittest.TestCase):
    def test_move_in_report_is_move_plus_14(self):
        plan = engine.build_plan({}, MOVE, TODAY)
        it = next(x for x in plan["items"] if x["id"] == "move-in-report")
        self.assertEqual(it["due_date"], "2027-01-24")
        self.assertEqual(it["days_left"], 34)
        self.assertTrue(it["legal"])
        self.assertEqual(it["bucket"], "later")

    def test_before_move_internet(self):
        plan = engine.build_plan({}, MOVE, TODAY)
        it = next(x for x in plan["items"] if x["id"] == "internet-tv")
        self.assertEqual(it["due_date"], "2027-01-05")
        self.assertEqual(it["days_left"], 15)
        self.assertFalse(it["legal"])

    def test_d_day_and_overdue(self):
        # Today is after the move date: the 14-day report has already expired.
        plan = engine.build_plan({}, "2026-12-01", "2026-12-21")
        self.assertEqual(plan["d_day"], -20)
        it = next(x for x in plan["items"] if x["id"] == "move-in-report")
        self.assertEqual(it["bucket"], "overdue")
        self.assertEqual(it["days_left"], -6)

    def test_bucket_edges(self):
        td = engine.parse_date("2027-01-10")
        for days, want in [(0, "today"), (1, "week"), (7, "week"), (8, "month"), (30, "month"), (31, "later")]:
            due = engine.parse_date("2027-01-10")
            from datetime import timedelta
            self.assertEqual(engine._bucket(due + timedelta(days=days), td), want)
        self.assertEqual(engine._bucket(None, td), "anytime")

    def test_counts_add_up(self):
        plan = engine.build_plan({"tenure": "rent", "children": "middle", "vehicle": True, "license": True, "pet": True}, MOVE, TODAY)
        self.assertEqual(sum(plan["counts"].values()), len(plan["items"]))

    def test_sorted_by_due_then_anytime(self):
        plan = engine.build_plan({"tenure": "rent", "license": True}, MOVE, TODAY)
        due = [it["due_date"] for it in plan["items"] if it["due_date"]]
        self.assertEqual(due, sorted(due))
        self.assertIsNone(plan["items"][-1]["due_date"])

    def test_invalid_profile_raises(self):
        with self.assertRaises(ValueError):
            engine.normalize_profile({"tenure": "castle"})
        with self.assertRaises(ValueError):
            engine.normalize_profile({"children": "baby"})
        p = engine.normalize_profile({"vehicle": "true", "pet": "0"})
        self.assertTrue(p["vehicle"])
        self.assertFalse(p["pet"])


class TestShareState(unittest.TestCase):
    def test_roundtrip(self):
        prof = {"tenure": "jeonse", "children": "high", "vehicle": True, "license": False, "pet": True, "business": False}
        token = engine.encode_state(prof, MOVE)
        self.assertNotIn("=", token)
        self.assertNotIn("+", token)
        self.assertNotIn("/", token)
        out = engine.decode_state(token)
        self.assertEqual(out["profile"], prof)
        self.assertEqual(out["move_date"], MOVE)

    def test_bad_tokens_return_none(self):
        self.assertIsNone(engine.decode_state(None))
        self.assertIsNone(engine.decode_state(""))
        self.assertIsNone(engine.decode_state("not-base64!!"))
        self.assertIsNone(engine.decode_state("eyJ2IjoyfQ"))  # {"v":2}

    def test_export_matches_tasks_py(self):
        exported = json.loads((ROOT / "web" / "tasks.json").read_text(encoding="utf-8"))
        self.assertEqual(exported["tasks"], TASKS)


class TestIcs(unittest.TestCase):
    def setUp(self):
        self.plan = engine.build_plan({"tenure": "rent", "license": True}, MOVE, TODAY)
        self.ics = engine.build_ics(self.plan)

    def test_structure(self):
        self.assertTrue(self.ics.startswith("BEGIN:VCALENDAR\r\n"))
        self.assertTrue(self.ics.endswith("END:VCALENDAR\r\n"))
        self.assertIn("DTSTART;VALUE=DATE:20270124", self.ics)   # move-in report
        self.assertIn("DTEND;VALUE=DATE:20270125", self.ics)
        self.assertEqual(self.ics.count("BEGIN:VEVENT"), len([it for it in self.plan["items"] if it["due_date"]]))

    def test_anytime_items_skipped(self):
        self.assertNotIn("driver-license", self.ics)

    def test_line_folding_75_octets(self):
        for line in self.ics.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 75, line)

    def test_escaping(self):
        esc = engine._ics_escape("a,b;c\\d\ne")
        self.assertEqual(esc, "a\\,b\\;c\\\\d\\ne")


if __name__ == "__main__":
    unittest.main()
