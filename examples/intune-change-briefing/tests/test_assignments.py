import json
import unittest
from pathlib import Path
from compare_assignments import review


class TestAssignments(unittest.TestCase):
    def test_example(self):
        root = Path(__file__).resolve().parents[1]
        before, after, change = [json.loads((root / p).read_text(encoding="utf-8"))
                                 for p in ("before.json", "after.json", "change.example.json")]
        self.assertEqual(review(before, after, change), (root / "review.example.md").read_text(encoding="utf-8"))
        self.assertIn("No direct assignment changes", review(before, before, change))
        with self.assertRaises(ValueError):
            review(before, dict(after, policy="Different"), change)
