"""Offline regressions for the independent Pro metadata view."""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from textual.widgets import Button, Static
from tui import GoogleAITUI
from pro_trials import PRO_PRODUCT, PRO_PRODUCTS, main, render_pro_trials, open_official_page
from sku_check_core import MAX_SKUS
from types import SimpleNamespace


def phase(price, period="P1Y"):
    return {"price_amount_micros": price, "billing_period": period,
            "currency": "USD", "recurrence_mode": 2, "billing_cycle_count": 1}


def offer(name, price, product=PRO_PRODUCT):
    return {"sku": product, "offer_id": name, "base_plan_id": "monthly",
            "phases": [phase(price), phase(19990000, "P1M")],
            "token": "PRIVATE_TOKEN", "account": "private@example.com"}


class ProTrialTests(unittest.TestCase):
    def test_introductory_periods_sort_short_to_long_and_keep_renewal(self):
        by_period = []
        for period in ("P1Y", "P2W", "P1M", "P3D"):
            row = offer(period, 0)
            row["phases"][0]["billing_period"] = period
            by_period.append(row)
        text = render_pro_trials({"status": "observed", "items": by_period})
        positions = [text.index(f"Offer: {period}") for period in ("P3D", "P2W", "P1M", "P1Y")]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(text.count("19.99 USD / P1M"), 4)

    def test_zero_price_numeric_and_string_and_renewal(self):
        result = {"status": "observed", "items": [
            offer("zero-number", 0), offer("zero-string", "0"),
            offer("paid", 1000000), offer("other-product", 0, "g1.other"),
            offer("boolean", False), offer("bad-price", "$0")]}
        text = render_pro_trials(result)
        self.assertIn("Observed zero-price first phases: 2", text)
        self.assertIn("zero-number", text)
        self.assertIn("zero-string", text)
        self.assertIn("19.99 USD / P1M", text)
        self.assertIn("not additive", text)
        self.assertIn("Eligibility: UNVERIFIED", text)
        for value in ("PRIVATE_TOKEN", "private@example.com", "other-product",
                      "Offer: paid", "Offer: boolean", "Offer: bad-price"):
            self.assertNotIn(value, text)

    def test_failure_never_displays_stale_results(self):
        text = render_pro_trials({"status": "timeout", "items": [offer("stale", 0)]})
        self.assertIn("timed out", text)
        self.assertNotIn("stale", text)
        self.assertIn("Observed zero-price first phases: 0", text)

    def test_empty_and_malformed_results(self):
        for data in (None, {}, {"status": []}, {"status": "observed", "items": "bad"}):
            self.assertIn("Observed zero-price first phases: 0", render_pro_trials(data))

    def test_cli_queries_all_pro_products_in_read_only_batches(self):
        with patch("pro_trials.check_skus", return_value={"status": "no_offers"}) as scan:
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--serial", "emulator-5554"]), 0)
            batches = [call.args for call in scan.call_args_list]
            self.assertTrue(all(serial == "emulator-5554" and len(batch) <= MAX_SKUS
                                for serial, batch in batches))
            self.assertEqual([sku for _, batch in batches for sku in batch], list(PRO_PRODUCTS))
            self.assertIn(f"Pro product IDs checked: {len(PRO_PRODUCTS)}", output.getvalue())
            self.assertIn("No checkout", output.getvalue())

    def test_batch_failure_discards_earlier_offers(self):
        results = [{"status": "observed", "items": [offer("first-batch-only", 0)]},
                   {"status": "timeout", "items": []}]
        with patch("pro_trials.check_skus", side_effect=results):
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--serial", "emulator-5554"]), 1)
        self.assertIn("timed out", output.getvalue())
        self.assertNotIn("first-batch-only", output.getvalue())

    def test_renderer_accepts_offers_from_another_pro_product(self):
        sku = next(product for product in PRO_PRODUCTS if product != PRO_PRODUCT)
        text = render_pro_trials({"status": "observed", "items": [offer("another-pro-product", 0, sku)]})
        self.assertIn("Offer: another-pro-product", text)


class ProOfficialNavigationTests(unittest.TestCase):
    @patch("pro_trials.subprocess.run")
    @patch("pro_trials.online_serials", return_value=["emulator-5554", "emulator-5556"])
    @patch("pro_trials.locate_adb", return_value="adb")
    def test_fixed_destination_and_exact_device(self, locate, devices, run):
        run.return_value = SimpleNamespace(returncode=0, stdout="Status: ok\n")
        for action, url in (
            ("enroll", "https://one.google.com/"),
            ("subscriptions", "https://play.google.com/store/account/subscriptions"),
        ):
            self.assertEqual(open_official_page("emulator-5554", action), "opened")
            self.assertEqual(run.call_args.args[0], [
                "adb", "-s", "emulator-5554", "shell", "am", "start", "-W",
                "-a", "android.intent.action.VIEW", "-d", url])
        self.assertEqual(run.call_count, 2)

    @patch("pro_trials.subprocess.run")
    @patch("pro_trials.online_serials", return_value=["emulator-5556"])
    @patch("pro_trials.locate_adb", return_value="adb")
    def test_wrong_device_and_arbitrary_destination_rejected(self, locate, devices, run):
        self.assertEqual(open_official_page("emulator-5554", "enroll"), "device_offline")
        self.assertEqual(open_official_page("emulator-5556", "https://example.com"), "invalid_request")
        self.assertEqual(open_official_page("bad serial", "enroll"), "invalid_request")
        run.assert_not_called()

    @patch("pro_trials.subprocess.run", return_value=SimpleNamespace(returncode=0, stdout="Error: unable to resolve Intent"))
    @patch("pro_trials.online_serials", return_value=["emulator-5554"])
    @patch("pro_trials.locate_adb", return_value="adb")
    def test_failed_intent_is_not_reported_open(self, locate, devices, run):
        self.assertEqual(open_official_page("emulator-5554", "enroll"), "launch_failed")


class ProDashboardTests(unittest.IsolatedAsyncioTestCase):
    async def test_dashboard_runs_pro_in_live_status(self):
        with tempfile.TemporaryDirectory() as directory:
            app = GoogleAITUI(repo=Path(directory))
            result = SimpleNamespace(
                returncode=0, stdout="GOOGLE AI PRO - READ-ONLY TRIAL METADATA\nObserved offers: 1"
            )
            with (
                patch.object(app, "_checkout_device", return_value="emulator-5554"),
                patch.object(app, "_poll_connection"),
                patch("tui.subprocess.run", return_value=result) as scan,
            ):
                async with app.run_test(size=(90, 20)) as pilot:
                    self.assertTrue(app.query_one("#settings_group").display)
                    self.assertTrue(app.query_one("#quickstart").visible)
                    await pilot.click("#tab_ultra")
                    self.assertTrue(app.query_one("#workflow_actions").display)
                    self.assertFalse(app.query_one("#settings_group").display)
                    await pilot.click("#tab_pro")
                    self.assertFalse(app.query_one("#welcome_panel").display)
                    pro = app.query_one("#pro_group")
                    button = pro.query_one("#run_pro_step", Button)
                    self.assertTrue(pro.region.contains_region(button.region))
                    self.assertLess(app.query_one("#status_panel").region.y, 19)
                    await pilot.click(button)
                    await app.workers.wait_for_complete()
                    scan.assert_called_once()
                    self.assertEqual(scan.call_args.args[0][-2:], ["--serial", "emulator-5554"])
                    self.assertIn("Observed offers: 1", str(app.query_one("#message", Static).render()))
                    self.assertFalse(button.disabled)
                    self.assertGreater(app.query_one("#status_panel").region.height, 3)


if __name__ == "__main__":
    unittest.main()
