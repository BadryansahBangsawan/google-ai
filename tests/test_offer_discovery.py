"""Offer discovery and dynamic Step 5+ allocation tests (entirely offline)."""
from __future__ import annotations

import unittest

from offer_discovery import (
    ExtraOffer, MAX_EXTRA_OFFERS, merge_extra_offers, offer_details,
    offer_step_label, parse_sku_check, parse_step1,
)


class OfferDiscoveryTests(unittest.TestCase):
    def test_historical_offers_are_metadata_only(self):
        report = {"offers": [
            {"product": "g1.2tb.ai.subs_variant", "id": "12months-eft"},
            {"product": "g1.2tb.ai.subs_variant", "id": "6months-eft-ss-2026"},
            {"product": "g1.2tb.ai.subs_variant", "id": "12months-eft"},
        ]}
        offers = merge_extra_offers(parse_step1(report))
        self.assertEqual(len(offers), 2)
        for item in offers:
            self.assertIn("(view)", offer_step_label(5, item))
            self.assertIn("no automatic checkout", offer_details(item))

    def test_empty_report_has_no_offer_positions(self):
        self.assertEqual(merge_extra_offers(parse_step1({"offers": []})), [])

    def test_custom_sku_merge_is_deterministic_and_token_free(self):
        sku_result = {"status": "observed", "items": [{
            "sku": "g1.play.20tb",
            "offer_id": "promo-2026",
            "base_plan_id": "monthly",
            "token": "DO_NOT_DISPLAY",
            "phases": [{
                "price_amount_micros": "19990000", "currency": "USD",
                "billing_period": "P1M", "purchaseToken": "SECRET",
            }],
        }]}
        after = merge_extra_offers(
            parse_step1({"offers": [
                {"product": "g1.play.20tb", "id": "promo-2026", "micros": "19990000"},
            ]}), parse_sku_check(sku_result)
        )
        self.assertEqual(len(after), 1)
        self.assertEqual(after[0].currency, "USD")
        self.assertNotIn("DO_NOT_DISPLAY", repr(after))
        self.assertNotIn("SECRET", offer_details(after[0]))

    def test_distinct_base_plans_are_not_collapsed(self):
        primary = ExtraOffer("g1.play.20tb", "intro")
        monthly = ExtraOffer("g1.play.20tb", "intro", "monthly", source="sku")
        yearly = ExtraOffer("g1.play.20tb", "intro", "yearly", source="sku")
        self.assertEqual(merge_extra_offers([primary, yearly, monthly, monthly]),
                         [monthly, yearly])

    def test_bare_base_plan_does_not_collide_with_named_offer(self):
        raw = {"status": "observed", "items": [
            {"sku": "g1.example", "base_plan_id": "monthly", "offer_id": value}
            for value in ("", "base-plan-monthly", "")
        ]}
        rows = merge_extra_offers(parse_sku_check(raw))
        self.assertEqual({row.offer_id for row in rows}, {"", "base-plan-monthly"})
        self.assertEqual(len(rows), 2)

    def test_offer_model_has_no_checkout_capability(self):
        self.assertFalse(hasattr(ExtraOffer("g1.example", "offer"), "legacy_checkout_supported"))

    def test_bounded_sanitized_and_no_observation_on_error(self):
        items = [{"product": "g1.play.20tb", "id": "o" + str(i)}
                 for i in range(MAX_EXTRA_OFFERS + 10)]
        items.append({"product": "g1.play.20tb;rm -rf", "id": "bad"})
        self.assertEqual(parse_step1({"offers": [items[-1]]}), [])
        offers = merge_extra_offers(parse_step1({"offers": items}))
        self.assertEqual(len(offers), MAX_EXTRA_OFFERS)
        self.assertEqual(parse_sku_check({"status": "timeout", "items": items}), [])
        self.assertTrue(all(";" not in row.product for row in offers))


if __name__ == "__main__":
    unittest.main()
