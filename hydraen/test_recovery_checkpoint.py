from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import unittest

from cognitive_cycle import Candidate, Measurement, run_cycle
from recovery_checkpoint import make_checkpoint, restore_checkpoint

NOW = datetime(2026, 12, 24, 10, tzinfo=timezone.utc)
CANON = "a" * 64

def fixture():
    a = Measurement(4, "a", "first", NOW, NOW)
    b = Measurement(4, "b", "second", NOW, NOW)
    return run_cycle(Candidate("original", "fixture", "units", a, b), (),
                     instance_id="fixture-alpha", cycle_id="one", as_of=NOW,
                     objective="minimize").journal

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.journal = fixture()
        self.checkpoint = make_checkpoint(self.journal, instance_id="fixture-alpha",
                                          canon_sha256=CANON)

    def restore(self, payload=None, **kw):
        args = dict(expected_sha256=self.checkpoint.sha256,
                    expected_instance_id="fixture-alpha", expected_canon_sha256=CANON)
        args.update(kw)
        return restore_checkpoint(payload if payload is not None else self.checkpoint.payload,
                                  **args)

    def test_fresh_directory_recovery_preserves_receipts(self):
        with TemporaryDirectory() as one, TemporaryDirectory() as two:
            original = Path(one) / "seed.json"
            mirror = Path(two) / "seed.json"
            original.write_bytes(self.checkpoint.payload)
            mirror.write_bytes(original.read_bytes())
            original.write_bytes(b"simulated corruption")
            with self.assertRaises(ValueError):
                self.restore(original.read_bytes())
            recovered = self.restore(mirror.read_bytes())
            self.assertEqual(recovered, self.journal)
            self.assertEqual(recovered.active_as_of(NOW), self.journal.active_as_of(NOW))

    def test_wrong_identity_or_canon_held(self):
        for args in ({"expected_instance_id": "fixture-omega"},
                     {"expected_canon_sha256": "b" * 64}):
            with self.assertRaises(ValueError):
                self.restore(**args)

    def test_tampering_rejected(self):
        with self.assertRaises(ValueError):
            self.restore(self.checkpoint.payload + b" ")

    def test_matching_digest_does_not_allow_unknown_authority_fields(self):
        data = json.loads(self.checkpoint.payload)
        data["authorization"] = True
        payload = json.dumps(data).encode()
        with self.assertRaises(ValueError):
            self.restore(payload, expected_sha256=hashlib.sha256(payload).hexdigest())

    def test_cross_instance_payload_rejected_before_checkpoint(self):
        with self.assertRaises(ValueError):
            make_checkpoint(self.journal, instance_id="other", canon_sha256=CANON)

    def test_checkpoint_is_deterministic(self):
        self.assertEqual(self.checkpoint, make_checkpoint(
            self.journal, instance_id="fixture-alpha", canon_sha256=CANON))
