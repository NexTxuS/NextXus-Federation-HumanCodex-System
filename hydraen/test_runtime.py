import unittest
from runtime import plan, directive_status

class GenesisTests(unittest.TestCase):
    def test_minimal(self):
        self.assertEqual(plan().perspectives, ("null",))
    def test_complex(self):
        self.assertEqual(len(plan(complex_task=True).perspectives), 6)
    def test_temporal(self):
        self.assertIn("past", plan(temporal=True).perspectives)
    def test_no_execution(self):
        self.assertFalse(plan(complex_task=True).execution_allowed)
    def test_collective(self):
        self.assertEqual(directive_status("collective_specific"), "not_applicable")
    def test_external(self):
        self.assertEqual(directive_status("federation_wide"), "pending_authenticated_review")
    def test_unknown(self):
        self.assertEqual(directive_status("other"), "unknown_scope")

if __name__ == "__main__":
    unittest.main()
