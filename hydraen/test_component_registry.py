import unittest
from component_registry import Component, Requirement, Registry, SelectionBlocked, executive_registry
from alpha_executive import AlphaExecutive
from provider_router import ProviderReply


class Provider:
    provider_id = "fixture"
    interface_version = 1
    calls = 0

    def propose(self, request, max_units):
        self.calls += 1
        return ProviderReply("draft", self.provider_id, 1)


class RegistryTests(unittest.TestCase):
    def test_dependency_order_and_shared_cost_once(self):
        reg = executive_registry("fixture")
        out = reg.select(("reasoning-provider", "verification"), max_cost=4)
        self.assertEqual(tuple(c.component_id for c in out.components),
                         ("identity", "governance", "verification", "reasoning-provider"))
        self.assertEqual(out.selection_cost, 4)
        with self.assertRaises(SelectionBlocked):
            reg.select(("reasoning-provider",), max_cost=3)

    def test_missing_incompatible_and_cycle_rejected(self):
        a = Component("a", "identity", "1", dependencies=(Requirement("b", 1),))
        for items in ((a,), (a, Component("b", "memory", "1", interface=2)),
                      (a, Component("b", "memory", "1", dependencies=(Requirement("a", 1),)))):
            with self.subTest(items=items), self.assertRaises(ValueError):
                Registry(items)

    def test_isolation_preserves_baseline_and_blocks_dependents(self):
        original = executive_registry("fixture")
        isolated = original.isolate("verification", quarantine=True)
        self.assertEqual(original.get("verification").state, "active")
        self.assertEqual(isolated.get("verification").state, "quarantined")
        with self.assertRaises(SelectionBlocked):
            isolated.select(("reasoning-provider",))
        self.assertEqual(len(original.select(("reasoning-provider",)).components), 4)

    def test_replacement_is_standby_and_never_promotes(self):
        reg = executive_registry("fixture")
        staged = reg.stage(Component("next", "reasoning", "next-provider"))
        proposal = staged.replacement_proposal("reasoning-provider", "next")
        self.assertFalse(proposal.execution_allowed)
        self.assertEqual(staged.get("reasoning-provider").state, "active")
        self.assertEqual(staged.get("next").state, "standby")
        with self.assertRaises(SelectionBlocked):
            staged.select(("next",))

    def test_incompatible_contract_and_mode_rejected(self):
        reg = executive_registry("fixture")
        bad = reg.stage(Component("next", "reasoning", "v2", interface=2))
        with self.assertRaises(ValueError):
            bad.replacement_proposal("reasoning-provider", "next")
        with self.assertRaises(SelectionBlocked):
            reg.select(("reasoning-provider",), mode="collective")

    def test_executive_prohibits_calls_after_isolation_or_wrong_revision(self):
        for reg in (executive_registry("fixture").isolate("governance"), executive_registry("other")):
            p = Provider()
            result = AlphaExecutive(p, registry=reg).run("question")
            self.assertEqual(result.stop_reason, "capability_hold")
            self.assertEqual(p.calls, 0)

    def test_routine_temporal_and_complex_lens(self):
        p = Provider()
        r = AlphaExecutive(p).run("question", contested=False, complex_task=False)
        self.assertEqual(r.perspectives, ("null",))
        r = AlphaExecutive(p).run("question", contested=False, complex_task=False, temporal=True)
        self.assertEqual(r.perspectives, ("null", "past", "present", "future"))
        r = AlphaExecutive(p).run("question", max_selection_cost=3)
        self.assertEqual(r.stop_reason, "capability_hold")
        self.assertEqual(p.calls, 6)
