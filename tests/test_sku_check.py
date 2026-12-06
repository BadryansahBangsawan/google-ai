"""SKU Explorer safety and offline regression tests; no Android/emulator needed."""
from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import sku_check_core as core
import sku_check_runner as runner

ROOT = Path(__file__).resolve().parents[1]


class SKUMetadataTests(unittest.TestCase):
    def test_requires_explicit_bounded_skus(self):
        self.assertEqual(
            core.validate_skus(["g1.2tb.ai.subs_variant", "g1.2tb.ai.subs_variant"]),
            ["g1.2tb.ai.subs_variant"])
        for invalid in ([], ["not-sku"], ["g1.x;rm -rf"], ["g1.2tb"] * 11):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                core.validate_skus(invalid)

    def test_ordered_phases_and_token_stripping(self):
        payload = [{
            "sku": "g1.2tb.ai.subs_variant",
            "offer_id": "test-offer",
            "base_plan_id": "yearly",
            "token": "SECRET-DO-NOT-STORE",
            "email": "secret@example.com",
            "phases": [
                {
                    "price_amount_micros": "0",
                    "currency": "USD", "billing_period": "P1M",
                    "billing_cycle_count": 1, "recurrence_mode": 2,
                    "purchaseToken": "VERY-SECRET",
                },
                {
                    "price_amount_micros": "19990000",
                    "currency": "USD", "billing_period": "P1M",
                    "billing_cycle_count": 0, "recurrence_mode": 1,
                },
            ],
        }]
        got = core.sanitize_offers(payload, ["g1.2tb.ai.subs_variant"])
        self.assertEqual(got["status"], "observed")
        self.assertEqual(len(got["items"][0]["phases"]), 2)
        self.assertFalse(got["account_binding_verified"])
        self.assertFalse(got["eligibility_verified"])
        self.assertFalse(got["subscription_active_verified"])
        self.assertNotIn("SECRET", str(got))
        self.assertNotIn("secret@example.com", str(got))
        text = core.render_result(got)
        self.assertIn("Phase 1: 0.00 USD / P1M (1 cycle(s))", text)
        self.assertIn("Phase 2: 19.99 USD / P1M (ongoing)", text)
        self.assertLess(text.index("Phase 1:"), text.index("Phase 2:"))
        self.assertIn("PLAY ACCOUNT UNVERIFIED", text.splitlines()[0])
        self.assertIn("UNVERIFIED", text)
        self.assertNotIn("token", text.lower())

    def test_rejects_missing_currency_and_malformed_phases(self):
        result = core.sanitize_offers([{
            "sku": "g1.play.20tb", "offer_id": "example",
            "base_plan_id": "monthly", "phases": [{
                "price_amount_micros": "19990000",
                "billing_period": "P1M", "currency": "UNKNOWN"
            }]
        }], ["g1.play.20tb"])
        self.assertEqual(result["status"], "unusable_metadata")
        self.assertEqual(result["items"], [])
        self.assertEqual(result["unusable_skus"], ["g1.play.20tb"])
        self.assertEqual(result["missing_skus"], [])

    def test_invalid_first_phase_never_relabels_renewal(self):
        row = {"sku": "g1.example", "offer_id": "fixture", "base_plan_id": "monthly",
               "phases": [{"price_amount_micros": "0", "currency": "invalid",
                           "billing_period": "P1M"},
                          {"price_amount_micros": "1234000", "currency": "KWD",
                           "billing_period": "P1M"}]}
        result = core.sanitize_offers([row], ["g1.example"])
        self.assertEqual(result["status"], "unusable_metadata")
        self.assertNotIn("Phase 1:", core.render_result(result))
        row["phases"] = row["phases"][1:]
        result = core.sanitize_offers([row], ["g1.example"])
        self.assertIn("1.234 KWD / P1M (recurrence unknown)", core.render_result(result))

    def test_truncated_product_observation_not_reported_missing(self):
        result = core.sanitize_offers([], ["g1.example", "g1.other"],
                                      returned_skus=("g1.example",),
                                      no_offer_skus=("g1.example",), truncated=True)
        self.assertEqual(result["no_offer_skus"], ["g1.example"])
        self.assertEqual(result["missing_skus"], ["g1.other"])
        self.assertIn("truncated locally", core.render_result(result))

    def test_missing_and_no_offers_are_distinct(self):
        self.assertEqual(
            core.sanitize_offers([], ["g1.play.20tb"])["status"], "not_returned")
        self.assertEqual(
            core.sanitize_offers([{"sku": "g1.play.20tb", "no_offers": True}],
                                 ["g1.play.20tb"])["status"],
            "no_offers")

    def test_cleanup_wait_is_bounded(self):
        import threading
        blocked = threading.Event()
        try:
            self.assertFalse(runner._bounded_cleanup(blocked.wait, timeout=0.01))
        finally:
            blocked.set()
        self.assertTrue(runner._bounded_cleanup(lambda: None, timeout=1))

    def test_runner_reuses_noninstalling_adb_locator(self):
        with patch.object(runner, "locate_adb", return_value="fixture-adb") as locate:
            self.assertEqual(runner.find_adb(), "fixture-adb")
            locate.assert_called_once_with()

    def test_runner_fails_closed_without_adb(self):
        with patch.object(runner, "find_adb", return_value=None):
            out = runner.check_skus("emulator-5554", ["g1.play.20tb"])
        self.assertEqual(out["status"], "device_not_ready")
        self.assertEqual(out["items"], [])

    def test_runner_fails_closed_for_invalid_serial(self):
        with patch.object(runner, "find_adb", side_effect=RuntimeError("must not be called")) as find:
            out = runner.check_skus("../../bad", ["g1.play.20tb"])
            find.assert_not_called()
        self.assertEqual(out["status"], "device_not_ready")

    def test_runner_delegates_device_mapping_to_shared_engine(self):
        import ultra0
        from unittest.mock import sentinel

        original = ultra0.ADB
        with patch.object(ultra0, "get_target_frida_device",
                          return_value=sentinel.device) as shared:
            self.assertIs(runner._frida_device("mock-adb", "fixture-device", 123),
                          sentinel.device)
            shared.assert_called_once_with(123, "fixture-device")
        self.assertIs(ultra0.ADB, original)
        self.assertNotIn("enumerate_devices", (ROOT / "sku_check_runner.py").read_text(encoding="utf-8"))

    def test_query_javascript_has_no_checkout_path(self):
        js = (ROOT / "assets/frida/sku_query_readonly.js").read_text(encoding="utf-8")
        for forbidden in (
            "launchBillingFlow", "BillingFlowParams", "setOfferToken",
            "getOfferToken", "getPurchaseToken", "queryPurchasesAsync",
            "setOldPurchaseToken", "input tap"
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, js)
        self.assertIn("queryProductDetailsAsync", js)

    def test_step_one_uses_one_button_and_sku_runner_never_starts_checkout(self):
        ui = (ROOT / "tui.py").read_text(encoding="utf-8")
        runner = (ROOT / "sku_check_runner.py").read_text(encoding="utf-8")
        self.assertNotIn("sku_check_runner.py", ui)
        self.assertIn("OBSERVED OFFERS (READ-ONLY)", ui)
        self.assertNotIn('id="sku_explorer"', ui)
        self.assertNotIn("SKUExplorer(", ui)
        self.assertNotIn("launchBillingFlow", runner)

    def test_result_lists_skus_base_plans_offers_and_missing_candidates(self):
        raw = [{"sku": "g1.play.20tb", "offer_id": "intro",
                "base_plan_id": "monthly", "phases": [{
                    "price_amount_micros": "19990000", "currency": "USD",
                    "billing_period": "P1M"
                }]}]
        parsed = core.sanitize_offers(raw, ["g1.play.20tb", "g1.30tb"])
        output = core.render_result(parsed)
        self.assertIn("SKU: g1.play.20tb", output)
        self.assertIn("Offer: intro", output)
        self.assertIn("19.99 USD / P1M", output)
        self.assertIn("SKU: g1.30tb", output)
        self.assertIn("Not returned", output)
        self.assertNotIn("SECRET", output)
        self.assertEqual(parsed["missing_skus"], ["g1.30tb"])


@unittest.skipUnless(importlib.util.find_spec("textual") is not None,
                     "Textual is tested in Terminal UI previews with dependencies installed")
class StepOneSKUUITests(unittest.IsolatedAsyncioTestCase):
    async def test_one_step_one_button_and_supported_offer_list(self):
        from tempfile import TemporaryDirectory
        from textual.widgets import Button, Select, Static, RichLog
        from tui import GoogleAITUI

        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            async with app.run_test(size=(110, 35)) as pilot:
                self.assertEqual(app.query_one("#step", Select).value, 2)
                self.assertEqual(len(app.query("#sku_explorer")), 0)
                self.assertGreaterEqual(app.query_one("#quickstart", Button).region.width, 25)
                self.assertEqual(len(app.query("#progress Static")), 3)
                self.assertEqual(len(app.query("#settings_group .workflow-step")), 2)
                self.assertEqual(len(app.query("#stage_5")), 0)
                app._offer_report = {"offers": [{
                    "product": "g1.30gb", "id": "", "base_plan": "monthly",
                    "micros": "1000000", "period": "P1M", "currency": "USD",
                }]}
                app._render_offer_catalog()
                await pilot.pause()
                self.assertTrue(app.query_one("#offer_view", RichLog).display)
                self.assertTrue(app.query_one("#offers_title", Static).display)
                rendered = "\n".join(segment.text for strip in
                                     app.query_one("#offer_view", RichLog).lines
                                     for segment in strip)
                self.assertIn("g1.30gb", rendered)
                self.assertIn("(base plan)", rendered)
                self.assertIn("Eligibility: NOT VERIFIED", rendered)
                self.assertNotIn("g1.play.20tb", rendered)

    async def test_step_one_completes_without_launching_a_secondary_scan(self):
        from tempfile import TemporaryDirectory
        from device_diagnostics import ConnectionStatus
        from tui import GoogleAITUI, SetupNotice
        from tui_core import Outcome

        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            async with app.run_test(size=(110, 35)) as pilot:
                app._verified_account = "verified@example.test"
                app._selected_account = "verified@example.test"
                app._checked_device = "fixture-device"
                app._connection_state = ConnectionStatus("connected", ("fixture-device",))
                report = {
                    "status": "listed",
                    "detected_play_account": "verified@example.test",
                    "offers": [{"product": "g1.30gb", "id": "", "base_plan": "monthly",
                                "micros": "1000000", "period": "P1M"}],
                }
                with patch("tui.subprocess.Popen") as launch:
                    app._finished(1, Outcome("listed", "Offers listed", "Review"), report)
                    await pilot.pause()
                    launch.assert_not_called()
                self.assertIsInstance(app.screen, SetupNotice)
                self.assertTrue(app._offer_check_ready)

    async def test_windows_paid_steps_can_be_selected_without_step_one(self):
        from tempfile import TemporaryDirectory
        from textual.widgets import Button, Select
        from tui import Approval, GoogleAITUI

        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            app.windows_mode = True
            with patch.object(app, "_poll_connection"), \
                 patch.object(app, "_account_runtime_value", return_value=json.dumps({
                     "status": "ready", "account": "selected@example.test", "serial": "fixture-device",
                 })) as profile, patch.object(app, "choose_account_pressed") as choose, \
                 patch.object(app, "run_stage") as run:
                async with app.run_test(size=(90, 20)) as pilot:
                    self.assertIsNone(app._offer_report)
                    self.assertFalse(app._offer_check_ready)

                    for step in (2, 3, 4):
                        app.query_one("#step", Select).value = step
                        app._update_run_mode()
                        self.assertFalse(app.query_one("#run", Button).disabled)
                        self.assertFalse(app.query_one("#refresh_offers", Button).display)
                    await pilot.click("#tab_ultra")
                    await pilot.pause()
                    app.advanced_pressed()
                    await pilot.pause()
                    app.query_one("#step", Select).value = 3
                    app.action_run_selected()
                    await app.workers.wait_for_complete()
                    await pilot.pause()
                    choose.assert_not_called()
                    profile.assert_called_once_with("active-play-profile")
                    self.assertIsNone(app._selected_account)
                    self.assertIsInstance(app.screen, Approval)
                    self.assertIn("se***@example.test", app.screen.message_text)
                    run.assert_not_called()
                    app.screen.dismiss(True)
                    await pilot.pause()
                    run.assert_called_once_with(3)
                    self.assertEqual(app._history_account, "selected@example.test")
                    self.assertEqual(app._run_checkout_device, "fixture-device")
                    child = Mock()
                    app._child = child
                    app.manual_pressed()
                    child.stdin.write.assert_not_called()
                    app._received("EPLUS_PLAN_A_REVIEW")
                    child.stdin.write.assert_not_called()
                    app.manual_pressed()
                    child.stdin.write.assert_called_once_with("y\n")
                    app._child = None

    async def test_primary_offers_never_add_a_checkout_stage(self):
        from tempfile import TemporaryDirectory
        from textual.widgets import Select
        from tui import GoogleAITUI

        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            async with app.run_test(size=(110, 35)) as pilot:
                app._offer_check_ready = True
                app._offer_report = {"offers": [
                    {"product": "g1.2tb.ai.subs_variant", "id": "6months-eft-ss-2026", "micros": "0"},
                    {"product": "g1.play.20tb", "id": "offer-a"},
                ]}
                app._render_offer_catalog()
                await pilot.pause()
                self.assertEqual([node.id for node in app.query("#progress Static")],
                                 [f"stage_{step}" for step in range(2, 5)])
                self.assertEqual([node.id for node in app.query("#settings_group .workflow-step")],
                                 ["stage_0", "stage_1"])
                self.assertEqual(app.query_one("#step", Select).value, 2)
                with patch.object(app, "_start") as start:
                    app._confirm_stage(5, False)
                    start.assert_not_called()

    async def test_linux_transport_binding_rejects_device_replacement(self):
        import hashlib
        from tempfile import TemporaryDirectory
        from device_diagnostics import ConnectionStatus
        from tui import GoogleAITUI
        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            async with app.run_test(size=(110, 35)):
                binding = hashlib.sha256(b"fixture-a").hexdigest()
                app._remember_linux_transport(ConnectionStatus("connected", ("fixture-b",)), binding)
                self.assertIsNone(app._checked_device)
                app._remember_linux_transport(ConnectionStatus("connected", ("fixture-a",)), binding)
                self.assertEqual(app._checked_device, "fixture-a")

    async def test_last_plan_a_stage_requires_fresh_approval_on_retry(self):
        from tempfile import TemporaryDirectory
        from device_diagnostics import ConnectionStatus
        from textual.widgets import Button, Select
        from tui import Approval, GoogleAITUI
        from tui_core import Outcome

        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            async with app.run_test(size=(110, 35)) as pilot:
                app._checked_device = "fixture-device"
                app._selected_account = "preview@example.invalid"
                app._verified_account = "preview@example.invalid"
                app._connection_state = ConnectionStatus("connected", ("fixture-device",))
                app._finished(1, Outcome("listed", "Offers loaded", "Review"), {
                    "status": "listed",
                    "detected_play_account": "preview@example.invalid",
                    "offers": [
                        {"product": "g1.2tb.ai.subs_variant", "id": "12months-eft", "micros": "0"},
                        {"product": "g1.2tb.ai.subs_variant", "id": "6months-eft-ss-2026", "micros": "0"},
                    ],
                })
                await pilot.pause()
                app.screen.dismiss(False)
                await pilot.pause()
                self.assertTrue(app._offer_check_ready)
                for step in (2, 3, 4):
                    app.query_one("#step", Select).value = step
                    app._update_run_mode()
                    self.assertFalse(app.query_one("#run", Button).disabled)
                app.current_step = 4
                app._checked_device = "fixture-device"
                app._selected_account = "preview@example.invalid"
                app._verified_account = "preview@example.invalid"
                app._finished(4, Outcome("purchase_unavailable", "Unavailable", "Review Google Play"), None)
                await pilot.pause()
                self.assertTrue(app._offer_check_ready)
                self.assertFalse(app.query_one("#run", Button).disabled)
                with patch.object(app, "run_stage") as run:
                    app._confirm_stage(4, False)
                    await pilot.pause()
                    self.assertIsInstance(app.screen, Approval)
                    self.assertIn("RETRY SAFETY", app.screen.message_text)
                    run.assert_not_called()
                    app.screen.dismiss(False)
                    await pilot.pause()
                    run.assert_not_called()

    async def test_no_unobserved_step_five_execution(self):
        from tempfile import TemporaryDirectory
        from tui import GoogleAITUI

        with TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            async with app.run_test(size=(110, 35)):
                app._start(5, False)
                app._start(6, False)
                self.assertFalse(app.busy)
                self.assertIsNone(app.current_step)


if __name__ == "__main__":
    unittest.main()
