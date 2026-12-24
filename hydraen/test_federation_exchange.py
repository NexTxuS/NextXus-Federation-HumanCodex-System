from dataclasses import replace
import unittest
from federation_exchange import PublicReference, ReferenceExchange, prepare_exchange, receive_exchange

R = PublicReference("Keywebco/fixture", "a" * 40, "public/evidence.md", "b" * 64)

class ExchangeTests(unittest.TestCase):
    def test_explicit_public_reference_round_trip(self):
        permitted = frozenset({R})
        envelope = prepare_exchange("m1", (R,), verified_public=permitted)
        self.assertEqual(receive_exchange(envelope, verified_public=permitted,
                                          seen_ids=frozenset()), (R,))
        self.assertEqual(set(envelope.__dict__), {"message_id", "references"})

    def test_unknown_reference_cannot_be_exported_or_imported(self):
        with self.assertRaises(ValueError):
            prepare_exchange("m1", (R,), verified_public=frozenset())
        with self.assertRaises(ValueError):
            receive_exchange(ReferenceExchange("m1", (R,)), verified_public=frozenset(),
                             seen_ids=frozenset())

    def test_duplicate_id_rejected(self):
        permitted = frozenset({R})
        with self.assertRaises(ValueError):
            receive_exchange(ReferenceExchange("m1", (R,)), verified_public=permitted,
                             seen_ids=frozenset({"m1"}))

    def test_unpinned_or_traversal_reference_rejected(self):
        for args in ({"commit": "main"}, {"path": "../private.yaml"}, {"sha256": "bad"}):
            with self.assertRaises(ValueError):
                replace(R, **args)
