import unittest
from provider_router import OfflineRouter, ProviderReply

class FixtureProvider:
    interface_version = 1
    def __init__(self, name, fails=False, units=1):
        self.provider_id = name
        self.fails = fails
        self.units = units
        self.calls = 0

    def propose(self, request, max_units):
        self.calls += 1
        if self.fails:
            raise RuntimeError("fixture failure")
        return ProviderReply("hypothesis for " + request, self.provider_id, self.units)

class ProviderTests(unittest.TestCase):
    def test_provider_loss_falls_back_to_replaceable_adapter(self):
        first, second = FixtureProvider("first", True), FixtureProvider("second")
        result = OfflineRouter((first, second)).route("fixture", max_attempts=2, max_units=3)
        self.assertEqual([a.outcome for a in result.attempts], ["failed", "proposal"])
        self.assertEqual(result.reply.provider_id, "second")

    def test_attempts_and_interruption_limit_calls(self):
        first, second = FixtureProvider("first", True), FixtureProvider("second")
        router = OfflineRouter((first, second))
        self.assertIsNone(router.route("fixture", max_attempts=1, max_units=3).reply)
        self.assertIsNone(router.route("fixture", max_attempts=2, max_units=3, interrupted=True).reply)
        self.assertEqual((first.calls, second.calls), (1, 0))

    def test_overrun_prevents_fallback(self):
        first, second = FixtureProvider("first", units=4), FixtureProvider("second")
        result = OfflineRouter((first, second)).route("fixture", max_attempts=2, max_units=3)
        self.assertIsNone(result.reply)
        self.assertEqual(second.calls, 0)

    def test_contract_version_and_duplicates(self):
        first = FixtureProvider("first")
        with self.assertRaises(ValueError):
            OfflineRouter((first, first))
        old = FixtureProvider("old")
        old.interface_version = 0
        with self.assertRaises(ValueError):
            OfflineRouter((old,))
