"""Structural checks on the draft coverage map, not directive compliance."""
import ast
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent

class CoverageMapTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((HERE / "directive_coverage.json").read_text(encoding="utf-8"))

    def test_every_directive_and_truth_gate_is_listed_once(self):
        self.assertEqual([r["id"] for r in self.data["entries"]],
                         [f"DIR-{n:03d}" for n in range(74)])
        self.assertEqual(self.data["status"], "draft_not_certification")

    def test_partial_fixture_references_are_actual_test_functions(self):
        for entry in self.data["entries"]:
            self.assertTrue(entry["remaining"])
            self.assertIn(entry["status"], ("unassessed", "partial_fixture"))
            if entry["status"] == "unassessed":
                self.assertFalse(entry["evidence"])
            else:
                self.assertTrue(entry["evidence"])
                for ref in entry["evidence"]:
                    path, method = ref.split("::")
                    self.assertTrue(path.startswith("test_"))
                    self.assertEqual(Path(path).name, path)
                    parsed = ast.parse((HERE / path).read_text(encoding="utf-8"))
                    self.assertIn(method, {node.name for node in ast.walk(parsed)
                                           if isinstance(node, ast.FunctionDef)})
