import json
import unittest
from lineage_proposal import LineageProposal

class LineageTests(unittest.TestCase):
    def test_descriptor_is_only_a_proposal(self):
        p = LineageProposal("alpha", "candidate-omega", "a" * 64, "b" * 64)
        d = json.loads(p.public_descriptor())
        self.assertEqual(d["status"], "proposed_not_authorized")
        self.assertNotIn("credentials", d)
        self.assertNotIn("private_memory", d)
        self.assertNotIn("permissions", d)

    def test_same_identity_rejected(self):
        with self.assertRaises(ValueError):
            LineageProposal("alpha", "alpha", "a" * 64, "b" * 64)

    def test_unpinned_lineage_rejected(self):
        with self.assertRaises(ValueError):
            LineageProposal("alpha", "omega", "main", "b" * 64)
