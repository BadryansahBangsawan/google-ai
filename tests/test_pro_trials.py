"""Offline regressions for the independent Pro metadata view."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from pro_trials import PRO_PRODUCT, main, render_pro_trials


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


if __name__ == "__main__":
    unittest.main()
