"""Explainer tests: local text, Bedrock guard, and graceful fallback."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from movein import explain as ex  # noqa: E402
from movein import engine  # noqa: E402

MOVE = "2027-01-10"
TODAY = "2026-12-21"


class TestLocalExplanation(unittest.TestCase):
    def test_jeonse_mentions_jeonse(self):
        txt = ex.local_explanation("confirm-date", {"tenure": "jeonse"}, "ko")
        self.assertIn("전세", txt)
        self.assertIn("확정일자", txt)

    def test_rent_mentions_monthly(self):
        txt = ex.local_explanation("confirm-date", {"tenure": "rent"}, "ko")
        self.assertIn("월세", txt)

    def test_move_in_report_english_has_14_days(self):
        txt = ex.local_explanation("move-in-report", {}, "en")
        self.assertIn("14 days", txt)

    def test_unknown_item(self):
        self.assertIn("알 수", ex.local_explanation("nope", {}, "ko"))


class TestBedrockPath(unittest.TestCase):
    def setUp(self):
        self.plan = engine.build_plan({"tenure": "rent"}, MOVE, TODAY)
        self.item = next(it for it in self.plan["items"] if it["id"] == "move-in-report")

    def test_no_model_env_uses_rules(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ex.MODEL_ENV, None)
            out = ex.explain("move-in-report", {"tenure": "rent"}, "ko", self.item)
        self.assertEqual(out["source"], "rules")

    def test_good_reply_used(self):
        good = "이사한 날부터 14일 안에 전입신고를 마쳐야 합니다. 신고서의 우편물 전송 칸도 함께 체크하세요."
        out = ex.explain("move-in-report", {"tenure": "rent"}, "ko", self.item,
                         converse_fn=lambda system, user, mid, reg: good)
        self.assertEqual(out["source"], "bedrock")
        self.assertEqual(out["text"], good)

    def test_new_number_is_rejected(self):
        bad = "이사한 날부터 30일 안에 과태료 50만원을 내야 합니다. 전입신고도 하세요."  # 30 and 50 are not in the facts
        out = ex.explain("move-in-report", {"tenure": "rent"}, "ko", self.item,
                         converse_fn=lambda system, user, mid, reg: bad)
        self.assertEqual(out["source"], "rules")
        self.assertNotIn("50만원", out["text"])

    def test_too_short_reply_rejected(self):
        out = ex.explain("move-in-report", {"tenure": "rent"}, "ko", self.item,
                         converse_fn=lambda system, user, mid, reg: "전입신고 하세요.")
        self.assertEqual(out["source"], "rules")

    def test_exception_falls_back(self):
        def boom(*a):
            raise RuntimeError("bedrock down")
        out = ex.explain("move-in-report", {"tenure": "rent"}, "ko", self.item, converse_fn=boom)
        self.assertEqual(out["source"], "rules")
        self.assertIn("14일", out["text"])


if __name__ == "__main__":
    unittest.main()
