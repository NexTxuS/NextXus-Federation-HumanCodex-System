from datetime import datetime, timezone
import unittest
from alpha_fixture import demo

class AlphaFixtureTests(unittest.TestCase):
    def test_real_calculation_comparison_and_recovery(self):
        result, recovered = demo(datetime(2026, 12, 24, 10, tzinfo=timezone.utc))
        self.assertEqual([f.candidate.initial.value for f in result.findings], [50, 2])
        self.assertEqual(result.preferred, "variation")
        self.assertEqual(result.journal, recovered)
        self.assertFalse(result.plan.execution_allowed)
