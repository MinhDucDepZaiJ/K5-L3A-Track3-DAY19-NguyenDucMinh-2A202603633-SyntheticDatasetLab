"""Check verifier boundaries and replay the published dataset."""
import json
from pathlib import Path
import unittest

from lab.environment import Task, reset, shortest, verify
from lab.generate import generate, summarize


class LabTests(unittest.TestCase):
    def test_reference(self):
        for seed in range(100, 130):
            task = reset(seed)
            self.assertEqual(task, reset(seed))
            cost, path = shortest(task)
            self.assertEqual(cost, task.budget - 3)
            result = verify(task, path)
            self.assertTrue(result["pass"])
            self.assertEqual(cost, result["cost"])

    def test_verifier_cases(self):
        task = Task(((1, 1, 1), (0, 5, 1), (1, 1, 1)), 4)
        cases = [
            ("exact budget", ["E", "E", "S", "S"], "ok"),
            ("forged claim", {"pass": True, "cost": 0}, "invalid_format"),
            ("empty route", [], "wrong_goal"),
            ("incomplete route", ["E"], "wrong_goal"),
            ("nested action", [["E"]], "invalid_action"),
            ("boolean action", [True], "invalid_action"),
            ("cross a wall", ["S"], "blocked_cell"),
            ("leave the board", ["N"], "out_of_bounds"),
            ("loop", ["E", "W"], "repeated_cell"),
            ("expensive route", ["E", "S", "E", "S"], "over_budget"),
            ("append after goal", ["E", "E", "S", "S", "W"], "trailing_actions"),
            ("oversized route", ["E"] * 9, "too_many_steps"),
        ]
        for name, actions, expected in cases:
            with self.subTest(name=name):
                result = verify(task, actions)
                self.assertEqual(result["reason"], expected)
                self.assertIs(result["pass"], expected == "ok")
                print(f"{name}: {result['reason']}")

    def test_published_dataset(self):
        regenerated = generate(100, 30, 6)
        dataset = Path(__file__).resolve().parents[1] / "data"
        for filename, passed in (("kept.jsonl", True), ("rejected.jsonl", False)):
            published = [json.loads(line) for line in
                         (dataset / filename).read_text(encoding="utf-8").splitlines()]
            expected = [row for row in regenerated if row["verdict"]["pass"] is passed]
            self.assertEqual(published, json.loads(json.dumps(expected)))
            for row in published:
                spec = row["task"]
                task = Task(tuple(map(tuple, spec["grid"])), spec["budget"])
                self.assertEqual(verify(task, row["actions"]), row["verdict"])
        self.assertEqual(summarize(regenerated),
                         json.loads((dataset / "metrics.json").read_text(encoding="utf-8")))
