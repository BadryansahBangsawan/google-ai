"""Offline regressions for the independent Pro metadata view."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from pro_trials import PRO_PRODUCT, main, render_pro_trials, open_official_page
from types import SimpleNamespace


def phase(price, period="P1Y"):
    return {"price_amount_micros": price, "billing_period": period,
            "currency": "USD", "recurrence_mode": 2, "billing_cycle_count": 1}


def offer(name, price, product=PRO_PRODUCT):
    return {"sku": product, "offer_id": name, "base_plan_id": "monthly",
            "phases": [phase(price), phase(19990000, "P1M")],
            "token": "PRIVATE_TOKEN", "account": "private@example.com"}


class ProTrialTests(unittest.TestCase):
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

    def test_cli_queries_only_existing_pro_product(self):
        with patch("pro_trials.check_skus", return_value={"status": "no_offers"}) as scan:
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--serial", "emulator-5554"]), 0)
            scan.assert_called_once_with("emulator-5554", [PRO_PRODUCT])
            self.assertIn("No checkout", output.getvalue())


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


if __name__ == "__main__":
    unittest.main()
