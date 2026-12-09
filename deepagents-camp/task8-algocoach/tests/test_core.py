"""Boundary scoring, context minimization and durable per-student storage."""

import asyncio
import json
import tempfile
import unittest
from bisect import bisect_left
from pathlib import Path

from algocoach.domain import CASES, grade_answers, load_context
from algocoach.storage import JsonSnapshotStore


class CoreTests(unittest.TestCase):
    def test_case_oracles_match_python_bisect(self):
        for case in CASES.values():
            self.assertEqual(case["expected"], bisect_left(case["a"], case["x"]))

    def test_duplicate_error_produces_specific_feedback(self):
        result = grade_answers({"empty": 0, "duplicate": 2, "past_end": 4})
        self.assertEqual(result["passed"], 2)
        self.assertEqual([r["case"] for r in result["cases"] if not r["passed"]], ["duplicate"])
        self.assertIn("相等时不能立即返回", result["weakness"])

    def test_correct_answers_do_not_invent_a_failure(self):
        result = grade_answers({"empty": 0, "duplicate": 1, "past_end": 4})
        self.assertEqual(result["passed"], 3)
        self.assertNotIn("不能立即返回", result["weakness"])

    def test_bad_answers_are_rejected(self):
        for answers in ({}, {"empty": False, "duplicate": 1, "past_end": 4},
                        {"empty": 0, "duplicate": "1", "past_end": 4}):
            with self.assertRaises(ValueError):
                grade_answers(answers)

    def test_adapter_omits_unshared_answers_and_provider_messages(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "context.json"
            path.write_text(json.dumps({"schema_version": 2,
                "question": {"title": "二分", "prompt_html": "<p>题面</p>"},
                "content": "帮我理解", "help_context": {"excerpt": {"text": "主动选段"}},
                "answers": "UNSHARED", "provider_messages": "HIDDEN_HISTORY",
                "email": "PRIVATE_IDENTITY"}), encoding="utf-8")
            context = load_context(path)
            self.assertEqual(context["statement"], "题面")
            self.assertEqual(context["excerpt"], "主动选段")
            for secret in ("UNSHARED", "HIDDEN_HISTORY", "PRIVATE_IDENTITY"):
                self.assertNotIn(secret, str(context))

    def test_restart_isolation_and_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory.json"
            store = JsonSnapshotStore(path)
            store.put(("algocoach", "alice"), "weakness", {"text": "左边界"})
            reopened = JsonSnapshotStore(path)
            self.assertEqual(reopened.get(("algocoach", "alice"), "weakness").value["text"], "左边界")
            self.assertIsNone(reopened.get(("algocoach", "bob"), "weakness"))
            reopened.delete(("algocoach", "alice"), "weakness")
            self.assertIsNone(JsonSnapshotStore(path).get(("algocoach", "alice"), "weakness"))

    def test_snapshot_pagination_and_async_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory.json"
            store = JsonSnapshotStore(path)
            from langgraph.store.base import PutOp
            store.batch([PutOp(("student",), str(i), {"index": i}) for i in range(105)])
            asyncio.run(store.aput(("student", "nested"), "x", {"index": 999}))
            reopened = JsonSnapshotStore(path)
            self.assertEqual(len(reopened.search(("student",), limit=200)), 106)
            self.assertEqual(reopened.get(("student", "nested"), "x").value["index"], 999)


if __name__ == "__main__":
    unittest.main()
