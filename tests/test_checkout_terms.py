"""Regression: no legacy checkout entrypoint may reach a device."""
import unittest
from unittest.mock import patch

import ultra0


class CheckoutRetirementTests(unittest.TestCase):
    def test_paid_helpers_removed(self):
        for name in ("read_purchase_token", "confirm_zero", "assess_checkout_terms", "add_card", "add_account"):
            self.assertFalse(hasattr(ultra0, name), name)

    def test_internal_paid_paths_fail_before_device_access(self):
        with patch.object(ultra0, "current_play_account") as account, patch.object(ultra0, "get_target_frida_device") as device:
            with self.assertRaisesRegex(ValueError, "retired"):
                ultra0.process("fixture@example.test")
            with self.assertRaisesRegex(ValueError, "retired"):
                ultra0.run_trial(123)
            account.assert_not_called()
            device.assert_not_called()

    def test_read_only_query_builder_rejects_paid_options(self):
        for options in ({"list_only": False}, {"stack": True}, {"old_token": "fixture"}, {"stack_mode": 1}):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, "retired"):
                ultra0.build_js(**options)


if __name__ == "__main__":
    unittest.main()
