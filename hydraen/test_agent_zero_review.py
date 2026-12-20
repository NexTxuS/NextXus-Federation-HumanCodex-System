from datetime import datetime, timedelta, timezone
import unittest

from agent_zero_review import Check, Evidence, classify_change, review_claim


NOW = datetime(2026, 12, 20, 20, tzinfo=timezone.utc)


def item(kind="observation", direction="supports", origin="probe", source="log",
         observed=NOW, available=NOW):
    return Evidence(source, origin, kind, direction, "test evidence", observed, available)


class AgentZeroReviewTests(unittest.TestCase):
    def test_conflicting_observations_are_not_voted_away(self):
        evidence = (item(), item(origin="other-probe"), item(direction="disputes"))
        result = review_claim("The service answered", as_of=NOW, evidence=evidence)
        self.assertEqual(result.status, "conflict")
        self.assertEqual(result.available, evidence)
        self.assertEqual(result.disputing_origins, ("probe",))

    def test_assumptions_and_inferences_cannot_be_promoted(self):
        evidence = (item(kind="assumption"), item(kind="inference"))
        result = review_claim("The service answered", as_of=NOW, evidence=evidence)
        self.assertEqual(result.status, "unsupported")
        self.assertEqual(result.supporting_origins, ())
        self.assertEqual(result.available, evidence)

    def test_three_copies_of_one_report_count_as_one_declared_origin(self):
        evidence = tuple(item(source=s) for s in ("original", "copy A", "copy B"))
        result = review_claim("The service answered", as_of=NOW, evidence=evidence)
        self.assertEqual(result.supporting_origins, ("probe",))
        self.assertEqual(result.status, "supports_only")

    def test_later_receipts_cannot_change_a_historical_review(self):
        later = item(direction="disputes", available=NOW + timedelta(minutes=5))
        evidence = (item(), later)
        then = review_claim("The service answered", as_of=NOW, evidence=evidence)
        now = review_claim("The service answered", as_of=later.available_at, evidence=evidence)
        self.assertEqual(then.status, "supports_only")
        self.assertEqual(then.not_yet_available, (later,))
        self.assertEqual(now.status, "conflict")

    def test_action_relevant_blocker_reports_condition_for_resuming(self):
        check = Check("Did a live chat complete?", True, "A test account is authorized")
        result = review_claim("Chat works", as_of=NOW, checks=(check,))
        self.assertEqual(result.status, "unsupported")
        self.assertIsNone(result.next_check)
        self.assertEqual(result.stop_reason, "awaiting_conditions")
        self.assertEqual(result.blocked_checks, (check,))

    def test_ignores_a_check_that_cannot_change_the_decision(self):
        check = Check("What color is the icon?", False)
        result = review_claim("Chat works", as_of=NOW, checks=(check,))
        self.assertIsNone(result.next_check)
        self.assertEqual(result.stop_reason, "no_decision_changing_check")

    def test_recommends_at_most_one_feasible_check_without_running_it(self):
        held = Check("Can production logs settle this?", True, "Logs are authorized")
        check = Check("Does the local fixture complete?", True)
        second = Check("Does another fixture complete?", True)
        result = review_claim("Chat works", as_of=NOW, checks=(held, check, second))
        self.assertEqual(result.next_check, check)
        self.assertEqual(result.blocked_checks, (held,))
        self.assertIsNone(result.stop_reason)

    def test_budget_exhaustion_does_not_imply_resolution(self):
        check = Check("Can a second source confirm this?", True)
        result = review_claim("Chat works", as_of=NOW, checks=(check,), remaining_checks=0)
        self.assertEqual(result.stop_reason, "budget_exhausted")
        self.assertEqual(result.status, "unsupported")

    def test_rejects_ambiguous_or_impossible_timing(self):
        with self.assertRaises(ValueError):
            review_claim("Chat works", as_of=NOW.replace(tzinfo=None))
        with self.assertRaises(ValueError):
            item(observed=NOW + timedelta(minutes=1), available=NOW)


class ChangeClassificationTests(unittest.TestCase):
    claim = "A local fallback could preserve continuity"

    def test_same_unverified_idea_can_be_explored_but_not_substituted(self):
        self.assertEqual(classify_change(self.claim, intent="explore"), "creative_candidate")
        self.assertEqual(classify_change(self.claim, intent="replace"), "unverified_replacement")

    def test_conflicting_evidence_keeps_replacement_unverified(self):
        report = review_claim(self.claim, as_of=NOW, evidence=(item(), item(direction="disputes")))
        self.assertEqual(
            classify_change(self.claim, intent="replace", evidence_review=report),
            "unverified_replacement",
        )

    def test_evidence_can_justify_reviewing_an_ordinary_revision(self):
        report = review_claim(self.claim, as_of=NOW, evidence=(item(),))
        self.assertEqual(
            classify_change(self.claim, intent="replace", evidence_review=report),
            "revision_candidate",
        )

    def test_protected_change_is_separate_even_if_framed_as_exploration(self):
        self.assertEqual(
            classify_change(self.claim, intent="explore", protected_change=True),
            "protected_change",
        )

    def test_evidence_about_another_claim_cannot_justify_this_change(self):
        report = review_claim("The homepage responded", as_of=NOW, evidence=(item(),))
        with self.assertRaises(ValueError):
            classify_change(self.claim, intent="replace", evidence_review=report)


if __name__ == "__main__":
    unittest.main()
