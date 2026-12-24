from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from stat import S_IMODE
import os
import unittest
from alpha_fixture import demo, FIXTURE_CANON
from recovery_checkpoint import make_checkpoint
from checkpoint_store import save_checkpoint, load_checkpoint

@unittest.skipUnless(os.name == "posix", "POSIX private storage fixture")
class StoreTests(unittest.TestCase):
    def test_durable_round_trip_and_no_overwrite(self):
        _, journal = demo(datetime(2026, 12, 24, 10, tzinfo=timezone.utc))
        c = make_checkpoint(journal, instance_id="synthetic-alpha", canon_sha256=FIXTURE_CANON)
        with TemporaryDirectory() as path:
            root = Path(path)
            f = save_checkpoint(root, c)
            self.assertEqual(S_IMODE(f.stat().st_mode), 0o600)
            with self.assertRaises(FileExistsError):
                save_checkpoint(root, c)
            self.assertEqual(load_checkpoint(root, expected_sha256=c.sha256,
                             expected_instance_id="synthetic-alpha",
                             expected_canon_sha256=FIXTURE_CANON), journal)

    def test_rejects_shared_directory(self):
        _, journal = demo(datetime(2026, 12, 24, 10, tzinfo=timezone.utc))
        c = make_checkpoint(journal, instance_id="synthetic-alpha", canon_sha256=FIXTURE_CANON)
        with TemporaryDirectory() as path:
            root = Path(path)
            root.chmod(0o755)
            with self.assertRaises(ValueError):
                save_checkpoint(root, c)
