import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import canon_check


class CanonCheckTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.payload = {
            "gate": {"id": "DIR-000"},
            "count": 73,
            "directives": [{"id": f"DIR-{n:03d}"} for n in range(1, 74)],
        }
        self._write_fixture()

    def _write_fixture(self):
        self.files = {name: b"fixture" for name in canon_check.CANON_DIGESTS}
        self.files["directives.json"] = json.dumps(self.payload).encode()
        for name, raw in self.files.items():
            (self.root / name).write_bytes(raw)
        return {name: hashlib.sha256(raw).hexdigest() for name, raw in self.files.items()}

    def test_valid_fixture(self):
        with patch.object(canon_check, "CANON_DIGESTS", self._write_fixture()):
            self.assertEqual(canon_check.verify_canon(self.root), ())

    def test_reports_missing_and_changed_files(self):
        with patch.object(canon_check, "CANON_DIGESTS", self._write_fixture()):
            (self.root / "SEAL.yaml").unlink()
            (self.root / "directives.yaml").write_bytes(b"changed")
            self.assertEqual(canon_check.verify_canon(self.root), (
                "SEAL.yaml: missing or unreadable",
                "directives.yaml: SHA-256 mismatch",
            ))

    def test_rejects_reordered_ids_even_with_matching_fixture_digest(self):
        self.payload["directives"].reverse()
        with patch.object(canon_check, "CANON_DIGESTS", self._write_fixture()):
            self.assertEqual(len(canon_check.verify_canon(self.root)), 1)

    def test_requires_separate_gate(self):
        del self.payload["gate"]
        with patch.object(canon_check, "CANON_DIGESTS", self._write_fixture()):
            self.assertEqual(len(canon_check.verify_canon(self.root)), 1)
