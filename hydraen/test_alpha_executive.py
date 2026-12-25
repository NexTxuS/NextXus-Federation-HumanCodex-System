import unittest
from datetime import datetime, timezone
from alpha_executive import AlphaExecutive
from provider_router import ProviderReply

NOW = datetime(2026, 12, 24, tzinfo=timezone.utc)


class Fixture:
    interface_version = 1
    provider_id = "fixture"

    def __init__(self, fail_at=None, excessive=False):
        self.prompts = []
        self.fail_at = fail_at
        self.excessive = excessive

    def propose(self, prompt, max_units):
        self.prompts.append(prompt)
        if self.fail_at == len(self.prompts):
            raise RuntimeError("offline failure")
        return ProviderReply(f"draft {len(self.prompts)}", self.provider_id,
                             max_units + 1 if self.excessive else 1)


class ExecutiveTests(unittest.TestCase):
    def run_fixture(self, fixture, **kw):
        return AlphaExecutive(fixture).run("question", clock=lambda: NOW,
                                           session_id="test", **kw)

    def test_complete_cycle_no_independent_truth_or_authority(self):
        f = Fixture()
        r = self.run_fixture(f)
        self.assertEqual(r.phases, ("calculate", "recalculate", "variation"))
        self.assertEqual(r.proposal, "draft 3")
        self.assertIn("calculate: draft 1", f.prompts[1])
        self.assertIn("recalculate: draft 2", f.prompts[2])
        self.assertEqual(r.reserved_units, 768)
        self.assertFalse(r.execution_allowed)
        for entry in r.journal.entries:
            self.assertEqual(entry.evidence_status, "unsupported")
            self.assertEqual(entry.disposition, "hold_for_evidence")
            self.assertEqual(entry.references, ())

    def test_budget_is_reserved_across_all_calls(self):
        f = Fixture()
        r = self.run_fixture(f, max_total_units=500)
        self.assertEqual((r.stop_reason, r.reserved_units, len(f.prompts)),
                         ("budget_exhausted", 256, 1))
        self.assertIsNone(r.proposal)

    def test_provider_failure_preserves_receipts_and_reservation(self):
        f = Fixture(fail_at=2)
        r = self.run_fixture(f)
        self.assertEqual((r.stop_reason, r.reserved_units, len(r.journal.entries)),
                         ("provider_failed", 512, 1))
        self.assertIsNone(r.proposal)

    def test_overrun_stops_without_retry(self):
        f = Fixture(excessive=True)
        r = self.run_fixture(f)
        self.assertEqual(r.stop_reason, "invalid_provider_reply")
        self.assertEqual(len(f.prompts), 1)
        self.assertEqual(r.journal.entries, ())

    def test_stop_before_and_after_provider(self):
        f = Fixture()
        self.assertEqual(self.run_fixture(f, stopped=lambda: True).reserved_units, 0)
        self.assertEqual(f.prompts, [])
        r = self.run_fixture(f, stopped=lambda: bool(f.prompts))
        self.assertEqual(r.stop_reason, "interrupted")
        self.assertEqual(r.journal.entries, ())

    def test_protected_or_unknown_scope_never_calls(self):
        f = Fixture()
        for scope in ("deployment", "private_export", "permission_change", "unknown"):
            self.assertEqual(self.run_fixture(f, scope=scope).stop_reason, "scope_hold")
        self.assertEqual(f.prompts, [])

    def test_invalid_bounds_and_identity(self):
        with self.assertRaises(ValueError):
            self.run_fixture(Fixture(), per_call_units=True)
        f = Fixture()
        f.interface_version = 0
        with self.assertRaises(ValueError):
            AlphaExecutive(f)
