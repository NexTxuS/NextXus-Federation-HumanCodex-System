from datetime import datetime, timedelta, timezone
from dataclasses import replace
import unittest

from cognitive_cycle import Candidate, Measurement, run_cycle
from decision_receipt import Journal

NOW = datetime(2026, 12, 24, 10, tzinfo=timezone.utc)

def measurement(n, source, *, origin=None, time=NOW):
    return Measurement(n, source, origin or source, time, time)

def candidate(name, first, second=None, same_origin=False):
    return Candidate(name, "synthetic task", "cost units",
                     measurement(first, name + ":initial"),
                     None if second is None else measurement(
                         second, name + ":repeat",
                         origin=name + ":initial" if same_origin else None))

def run(base, variations=(), **extra):
    return run_cycle(base, variations, instance_id="fixture-alpha",
                     cycle_id="fixture-cycle", as_of=NOW,
                     objective="minimize", **extra)

class CycleTests(unittest.TestCase):
    def test_calculate_recalculate_vary_compare_and_replay(self):
        result = run(candidate("original", 10, 10), (candidate("variation", 8, 8),))
        self.assertEqual(result.preferred, "variation")
        self.assertEqual(result.stop_reason, "improvement_candidate")
        self.assertEqual([x.candidate.name for x in result.findings], ["original", "variation"])
        self.assertEqual(Journal.from_jsonl(result.journal.to_jsonl()), result.journal)
        self.assertFalse(result.plan.execution_allowed)

    def test_variation_not_better(self):
        self.assertEqual(run(candidate("original", 5, 5),
                             (candidate("variation", 6, 6),)).stop_reason, "no_improvement")

    def test_conflict_not_voted_away(self):
        result = run(candidate("original", 10, 10), (candidate("variation", 8, 9),))
        self.assertIsNone(result.preferred)
        self.assertEqual(result.stop_reason, "unresolved_evidence")
        self.assertEqual(result.findings[1].receipt.evidence_status, "conflict")
        self.assertTrue(result.findings[1].receipt.dissent)

    def test_missing_or_shared_recalculation_is_unconfirmed(self):
        for v in (candidate("variation", 2), candidate("variation", 2, 2, True)):
            result = run(candidate("original", 10, 10), (v,))
            self.assertEqual(result.findings[1].state, "unconfirmed")
            self.assertIsNone(result.preferred)

    def test_protected_change_has_no_selection_even_when_better(self):
        result = run(candidate("original", 10, 10),
                     (candidate("variation", 2, 2),), protected_change=True)
        self.assertIsNone(result.preferred)
        self.assertEqual(result.stop_reason, "hold_for_authority")
        self.assertTrue(all(r.disposition == "hold_for_authority" for r in result.journal.entries))

    def test_budget_and_interruption_bound_work(self):
        b = candidate("original", 10, 10)
        v = (candidate("first", 2, 2), candidate("second", 1, 1))
        result = run(b, v, max_variations=1)
        self.assertEqual(result.stop_reason, "budget_exhausted")
        self.assertEqual(len(result.findings), 2)
        stopped = run(b, v, interrupted=True, journal=result.journal)
        self.assertEqual(stopped.stop_reason, "interrupted")
        self.assertEqual(stopped.journal, result.journal)

    def test_future_information_is_not_available(self):
        b = candidate("original", 10, 10)
        v = replace(candidate("variation", 2, 2),
                    recalculation=measurement(2, "future", time=NOW + timedelta(days=1)))
        result = run(b, (v,))
        self.assertEqual(result.findings[1].state, "unconfirmed")
        self.assertNotIn("future", result.findings[1].receipt.references)

    def test_different_scope_metric_or_duplicate_name_rejected(self):
        b = candidate("original", 10, 10)
        for v in (replace(candidate("variation", 2, 2), scope="different"),
                  replace(candidate("variation", 2, 2), metric="different"),
                  candidate("original", 2, 2)):
            with self.assertRaises(ValueError):
                run(b, (v,))
