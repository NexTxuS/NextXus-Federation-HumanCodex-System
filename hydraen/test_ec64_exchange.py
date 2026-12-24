from datetime import datetime, timedelta, timezone
import json
import unittest
from federation_exchange import PublicReference
from ec64_exchange import encode_references, decode_references
from vendor.ec64.ec64 import encode, decode, test_vectors

NOW = datetime(2026, 12, 24, 10, tzinfo=timezone.utc)
REF = PublicReference("Keywebco/fixture", "a" * 40, "public/evidence.md", "b" * 64)
ALLOWED = frozenset({REF})

class EchoTests(unittest.TestCase):
    def packet(self):
        return encode_references("m1", (REF,), recorded_at=NOW, verified_public=ALLOWED)

    def test_reference_roundtrip_and_timestamp(self):
        result = decode_references(*self.packet(), as_of=NOW, verified_public=ALLOWED,
                                   seen_ids=frozenset())
        self.assertEqual(result.references, (REF,))
        self.assertEqual(result.recorded_at, NOW)

    def test_unverified_reference_never_encoded(self):
        with self.assertRaises(ValueError):
            encode_references("m1", (REF,), recorded_at=NOW, verified_public=frozenset())

    def test_future_replayed_and_unknown_packets_rejected(self):
        for args in ({"as_of": NOW - timedelta(seconds=1)},
                     {"seen_ids": frozenset({"m1"})},
                     {"verified_public": frozenset()}):
            kwargs = {"as_of": NOW, "verified_public": ALLOWED, "seen_ids": frozenset()}
            kwargs.update(args)
            with self.subTest(args=args), self.assertRaises(ValueError):
                decode_references(*self.packet(), **kwargs)

    def test_private_or_authority_fields_rejected(self):
        data = json.loads(decode(*self.packet()))
        for key in ("private_memory", "authorization"):
            packet = encode(json.dumps({**data, key: "untrusted"}).encode())
            with self.assertRaises(ValueError):
                decode_references(*packet, as_of=NOW, verified_public=ALLOWED,
                                  seen_ids=frozenset())

    def test_canonical_codec_golden_payload(self):
        self.assertEqual(encode(b"Truth before comfort."),
                         ("raw", "AFRydXRoIGJlZm9yZSBjb21mb3J0Lg"))
        self.assertEqual(decode("raw", "AFRydXRoIGJlZm9yZSBjb21mb3J0Lg"),
                         b"Truth before comfort.")
