import unittest
from authority_boundary import classify_scope, PROTECTED_SCOPES

class BoundaryTests(unittest.TestCase):
    def test_all_protected_scopes_remain_held_even_with_claimed_approval(self):
        for scope in PROTECTED_SCOPES:
            with self.subTest(scope=scope):
                result = classify_scope(scope, externally_authorized=True)
                self.assertEqual(result.disposition, "hold_for_authenticated_authority")
                self.assertFalse(result.execution_allowed)

    def test_protected_label_takes_precedence(self):
        self.assertEqual(classify_scope("offline_review", protected=True).disposition,
                         "hold_for_authenticated_authority")

    def test_unknown_scope_fails_closed(self):
        self.assertFalse(classify_scope("unrecognized", externally_authorized=True).execution_allowed)
        self.assertEqual(classify_scope("unrecognized").disposition, "unknown_scope_hold")

    def test_offline_scope_does_not_enable_execution_capability(self):
        result = classify_scope("synthetic_fixture")
        self.assertEqual(result.disposition, "offline_review_only")
        self.assertFalse(result.execution_allowed)
