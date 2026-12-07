"""Offline regression tests; no real billing or Android interaction."""
import io
import unittest
from contextlib import redirect_stdout
from ultra_checkout import (ULTRA, ULTRA_LABELS, TRIAL_PRODUCTS, query_products, run,
                            parse_scan, approval_digest, LAUNCHED, CHANGED, review_text)
from sku_catalog import CATALOG

ULTRA20 = CATALOG.ultra_monthly_products['20 TB']
TRIAL_2M = "g1.2tb.ai.2months_eft"
TRIAL_12M = "g1.2tb.ai.12months_eft"

def trial(product, period, micros=0, token="PRIVATE-TRIAL"):
    return {"product": product, "id": "eft", "token": token,
            "phases": [{"micros": micros, "formatted": "$0.00", "currency": "USD", "period": period},
                       {"micros": 19990000, "formatted": "$19.99", "currency": "USD", "period": "P1M"}]}

def offer(micros=199990000, token="PRIVATE", currency="USD", product=ULTRA):
    return {"product": product, "id": "monthly", "token": token,
            "phases": [{"micros": micros, "formatted": "$199.99", "currency": currency, "period": "P1M"}]}

class Bridge:
    def __init__(self, rows, code=0):
        self.rows, self.code, self.launched = rows, code, []
        self.queried = []
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def query(self, products):
        self.queried.append(products)
        return self.rows
    def launch(self, message):
        self.launched.append(message)
        return {"code": self.code}

def invoke(bridge, **kwargs):
    with redirect_stdout(io.StringIO()) as out:
        code = run("emulator-5554", "tester@example.com", bridge_factory=lambda *_: bridge, **kwargs)
    return code, out.getvalue()

class UltraCheckoutTests(unittest.TestCase):
    def test_scan_and_approval(self):
        bridge = Bridge([offer()])
        code, output = invoke(bridge)
        self.assertEqual(code, 0)
        self.assertNotIn("PRIVATE", output)
        self.assertEqual(bridge.launched, [])
        rows = parse_scan(output)
        self.assertIsNotNone(rows)
        code, output = invoke(bridge, approved=approval_digest(rows))
        self.assertEqual(code, 0)
        self.assertIn(LAUNCHED, output)
        self.assertEqual(bridge.launched[0]["expectedProducts"], [ULTRA])

    def test_price_change_refuses_checkout(self):
        _, output = invoke(Bridge([offer()]))
        bridge = Bridge([offer(299990000)])
        code, output = invoke(bridge, approved=approval_digest(parse_scan(output)))
        self.assertEqual(code, 2)
        self.assertIn(CHANGED, output)
        self.assertEqual(bridge.launched, [])

    def test_invalid_and_ambiguous_price(self):
        for rows in ([], [offer(0)], [offer(), offer()], [offer(currency="")]):
            bridge = Bridge(rows)
            self.assertEqual(invoke(bridge)[0], 1)
            self.assertEqual(bridge.launched, [])

    def test_failed_launch_not_reported_success(self):
        _, output = invoke(Bridge([offer()]))
        bridge = Bridge([offer()], code=6)
        code, output = invoke(bridge, approved=approval_digest(parse_scan(output)))
        self.assertEqual(code, 1)
        self.assertNotIn(LAUNCHED, output)

    def test_20tb_scan_review_and_separate_checkout(self):
        self.assertEqual(ULTRA_LABELS[ULTRA20], "20 TB")
        bridge = Bridge([offer(product=ULTRA), offer(product=ULTRA20, micros=99990000)])
        code, output = invoke(bridge, product=ULTRA20)
        self.assertEqual(code, 0)
        rows = parse_scan(output)
        self.assertEqual(rows[-1]["product"], ULTRA20)
        self.assertIn("Ultra 20 TB", review_text(rows, "masked"))
        code, output = invoke(bridge, product=ULTRA20, approved=approval_digest(rows))
        self.assertEqual(code, 0)
        self.assertEqual(bridge.queried, [query_products(ULTRA20), query_products(ULTRA20)])
        self.assertEqual(bridge.launched[0]["expectedProducts"], [ULTRA20])
        self.assertEqual(len(bridge.launched[0]["items"]), 1)

    def test_bundle_trials_sorted_with_ultra_last(self):
        bridge = Bridge([trial(TRIAL_12M, "P12M"), offer(), trial(TRIAL_2M, "P2M")])
        code, output = invoke(bridge)
        self.assertEqual(code, 0)
        self.assertNotIn("PRIVATE", output)
        rows = parse_scan(output)
        self.assertEqual([row["product"] for row in rows], [TRIAL_2M, TRIAL_12M, ULTRA])
        text = review_text(rows, "masked")
        self.assertIn("Pro free trials in this checkout (2, $0 today)", text)
        self.assertIn("Ultra 30 TB: $199.99 (USD) per month — added last.", text)
        code, output = invoke(bridge, approved=approval_digest(rows))
        self.assertEqual(code, 0)
        launched = bridge.launched[0]
        self.assertEqual(launched["stage"], "ultra-stack")
        self.assertEqual(launched["expectedProducts"], [TRIAL_2M, TRIAL_12M, ULTRA])
        self.assertEqual([item["product"] for item in launched["items"]],
                         [TRIAL_2M, TRIAL_12M, ULTRA])

    def test_bundle_excludes_15_and_18_month_trials(self):
        rows = [trial("g1.2tb.ai.15months_eft", "P15M"),
                trial("g1.2tb.ai.18months_eft", "P18M"),
                trial(TRIAL_12M, "P15M"), trial(TRIAL_2M, "P18M"), offer()]
        bridge = Bridge(rows)
        code, output = invoke(bridge)
        self.assertEqual(code, 0)
        self.assertEqual([row["product"] for row in parse_scan(output)], [ULTRA])
        self.assertNotIn("g1.2tb.ai.15months_eft", TRIAL_PRODUCTS)
        self.assertNotIn("g1.2tb.ai.18months_eft", TRIAL_PRODUCTS)
        self.assertEqual(len(TRIAL_PRODUCTS), 17)

    def test_bundle_excludes_paid_or_duplicate_trials(self):
        rows = [trial(TRIAL_2M, "P2M", micros=100), trial(TRIAL_12M, "P12M"),
                trial(TRIAL_12M, "P12M", token="PRIVATE-DUP"), offer()]
        bridge = Bridge(rows)
        code, output = invoke(bridge)
        self.assertEqual(code, 0)
        self.assertEqual([row["product"] for row in parse_scan(output)], [TRIAL_12M, ULTRA])

    def test_bundle_change_refuses_checkout(self):
        _, output = invoke(Bridge([trial(TRIAL_2M, "P2M"), offer()]))
        bridge = Bridge([trial(TRIAL_2M, "P2M"), trial(TRIAL_12M, "P12M"), offer()])
        code, output = invoke(bridge, approved=approval_digest(parse_scan(output)))
        self.assertEqual(code, 2)
        self.assertIn(CHANGED, output)
        self.assertEqual(bridge.launched, [])

    def test_approval_for_other_sku_is_rejected(self):
        _, output = invoke(Bridge([offer()]))
        bridge = Bridge([offer(product=ULTRA20)])
        code, _ = invoke(bridge, product=ULTRA20, approved=approval_digest(parse_scan(output)))
        self.assertEqual(code, 2)
        self.assertEqual(bridge.launched, [])

    def test_unknown_product_is_rejected(self):
        bridge = Bridge([offer()])
        self.assertEqual(invoke(bridge, product="g1.unknown")[0], 1)
        self.assertEqual(bridge.queried, [])
