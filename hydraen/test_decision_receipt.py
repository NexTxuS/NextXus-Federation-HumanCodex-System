import json
from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta, timezone
import unittest

from agent_zero_review import Evidence, review_claim
from decision_receipt import DecisionReceipt, Journal


T0 = datetime(2026, 12, 20, 20, tzinfo=timezone.utc)
T1 = T0 + timedelta(minutes=10)
CLAIM = "A local fallback completed the synthetic task"


def example(*, protected=False, result=None):
    if result is None:
        evidence = (
            Evidence("fixture:first-run", "offline-fixture", "observation",
                     "supports", "First run completed", T0, T0),
            Evidence("fixture:estimate", "builder-estimate", "assumption",
                     "neutral", "Likely to repeat", T0, T0),
        )
        result = review_claim(CLAIM, as_of=T0, evidence=evidence)
    return DecisionReceipt.from_review(
        result, instance_id="alpha-fixture", receipt_id="r1", recorded_at=T1,
        recommendation="Test before integrating", rationale="Initial offline result",
        reopen_when="Repeat the same task with an independent fixture",
        protected_change=protected,
    )


class ReceiptTests(unittest.TestCase):
    def test_end_to_end_review_round_trip_keeps_labels_and_context(self):
        receipt = example()
        replay = Journal.from_jsonl(Journal().append(receipt).to_jsonl())
        self.assertEqual(replay.entries, (receipt,))
        self.assertEqual(receipt.assumptions, ("Likely to repeat",))
        self.assertEqual(receipt.inferences, ())
        self.assertEqual(receipt.references, ("fixture:first-run", "fixture:estimate"))
        self.assertEqual(receipt.disposition, "recommendation_only")
        self.assertEqual(receipt.evidence_as_of, T0)

    def test_protected_change_stays_on_hold_even_with_support(self):
        receipt = example(protected=True)
        self.assertEqual(receipt.evidence_status, "supports_only")
        self.assertEqual(receipt.disposition, "hold_for_authority")
        payload = json.loads(receipt.to_line())
        self.assertNotIn("approved", payload)
        self.assertEqual(DecisionReceipt.from_line(receipt.to_line()).disposition,
                         "hold_for_authority")

    def test_conflict_stays_visible_without_later_evidence(self):
        evidence = (
            Evidence("fixture:pass", "one", "observation", "supports", "Pass", T0, T0),
            Evidence("fixture:fail", "two", "observation", "disputes", "Fail", T0, T0),
            Evidence("fixture:later", "three", "observation", "supports", "Later", T1, T1),
        )
        receipt = example(result=review_claim(CLAIM, as_of=T0, evidence=evidence))
        self.assertEqual(receipt.disposition, "hold_for_evidence")
        self.assertEqual(receipt.dissent, ("Fail",))
        self.assertEqual(receipt.references, ("fixture:pass", "fixture:fail"))

    def test_revision_preserves_original_and_history_at_each_cutoff(self):
        earlier = Journal().append(example())
        revision = replace(earlier.entries[0], receipt_id="r2", supersedes="r1",
                           recorded_at=T1 + timedelta(minutes=1),
                           rationale="New observation changes the recommendation")
        later = earlier.append(revision)
        self.assertEqual(len(earlier.entries), 1)
        self.assertEqual(len(later.entries), 2)
        self.assertEqual(later.active_as_of(T0), ())
        self.assertEqual(later.active_as_of(T1), earlier.entries)
        self.assertEqual(later.active_as_of(revision.recorded_at), (revision,))
        with self.assertRaises(FrozenInstanceError):
            later._entries = ()

    def test_rejects_cross_instance_backdated_and_duplicate_records(self):
        receipt = example()
        journal = Journal().append(receipt)
        rejected = (
            replace(receipt, receipt_id="foreign", instance_id="omega-fixture"),
            replace(receipt, receipt_id="backdated", recorded_at=T0),
            receipt,
        )
        for entry in rejected:
            with self.subTest(entry=entry.receipt_id), self.assertRaises(ValueError):
                journal.append(entry)
        self.assertEqual(journal.entries, (receipt,))

    def test_rejects_invalid_links(self):
        receipt = example()
        journal = Journal().append(receipt)
        with self.assertRaises(ValueError):
            journal.append(replace(receipt, receipt_id="r2", supersedes="missing"))
        with self.assertRaises(ValueError):
            journal.append(replace(receipt, receipt_id="r2", supersedes="r1",
                                   claim="A different claim"))
        updated = journal.append(replace(receipt, receipt_id="r2", supersedes="r1"))
        with self.assertRaises(ValueError):
            updated.append(replace(receipt, receipt_id="r3", supersedes="r1"))

    def test_revision_cannot_remove_a_protected_hold(self):
        receipt = example(protected=True)
        journal = Journal().append(receipt)
        with self.assertRaises(ValueError):
            journal.append(replace(receipt, receipt_id="r2", supersedes="r1",
                                   protected_change=False))
        self.assertEqual(journal.entries[0].disposition, "hold_for_authority")

    def test_receipt_cannot_claim_a_future_evidence_cutoff(self):
        with self.assertRaises(ValueError):
            replace(example(), recorded_at=T0 - timedelta(minutes=1))
        with self.assertRaises(ValueError):
            replace(example(), recorded_at=T1.replace(tzinfo=None))

    def test_import_rejects_approval_fields_duplicate_keys_and_wrong_version(self):
        payload = json.loads(example().to_line())
        invalid = (
            json.dumps({**payload, "approved": True}),
            json.dumps({**payload, "schema_version": True}),
            json.dumps({**payload, "protected_change": 1}),
            '{"claim":"one",' + example().to_line()[1:],
        )
        for line in invalid:
            with self.subTest(line=line), self.assertRaises(ValueError):
                DecisionReceipt.from_line(line)


if __name__ == "__main__":
    unittest.main()
