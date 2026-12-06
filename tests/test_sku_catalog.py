"""Offline checks for the shared SKU catalog; no Android, Frida or billing."""
import copy
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CATALOG_FILE = ROOT / "assets" / "catalog" / "sku_catalog.json"
sys.path.insert(0, str(ROOT))

import sku_catalog  # noqa: E402
from sku_catalog import CATALOG, CatalogError, load_catalog, parse_catalog  # noqa: E402

spec = importlib.util.spec_from_file_location("ultra0_catalog", ROOT / "ultra0.py")
ultra0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ultra0)


def raw_catalog():
    return json.loads(CATALOG_FILE.read_text(encoding="utf-8"))


def js_var(script, name):
    match = re.search(r"var %s=(.*?);" % name, script)
    return json.loads(match.group(1)) if match else None


class CatalogContentTests(unittest.TestCase):
    def test_paid_stage_contract_is_unchanged(self):
        self.assertEqual([s.step for s in CATALOG.checkout_stages], [2, 3, 4, 5])
        self.assertEqual([s.plan for s in CATALOG.checkout_stages],
                         ["pro12", "pro6", "pro6b", "pro6c"])
        self.assertEqual(
            [(s.stack, s.optional, s.months) for s in CATALOG.checkout_stages],
            [(False, False, 12), (True, False, 6),
             (True, False, 6), (True, True, 6)])
        offer_ids = [s.offer_id for s in CATALOG.checkout_stages]
        self.assertEqual(len(offer_ids), len(set(offer_ids)))

    def test_plan_a_and_legacy_catalog_entries_are_valid(self):
        self.assertEqual(len({CATALOG.plan_a_base, CATALOG.plan_a_gmail_addon,
                              CATALOG.plan_a_ultra}), 3)
        self.assertEqual(set(CATALOG.legacy_queries), {"auto", "20x", "5x"})
        for products in CATALOG.legacy_queries.values():
            self.assertTrue(products)
            self.assertEqual(len(products), len(set(products)))

    def test_scan_list_is_valid_and_includes_checkout_product(self):
        products = CATALOG.pro_trial_products
        self.assertLessEqual(len(products), sku_catalog.MAX_SCAN_PRODUCTS)
        self.assertEqual(len(products), len(set(products)))
        self.assertIn(CATALOG.checkout_product, products)
        self.assertIn(CATALOG.pro_15_month_product, products)

    def test_pro_trial_sku_format_is_shared_by_catalog_scan_and_approval(self):
        product = "g1." + ("a" * 78) + "-" + ("b" * 15)
        data = raw_catalog()
        data["pro_trials"]["products"].append(product)
        catalog = parse_catalog(data)
        self.assertIn(product, catalog.pro_trial_products)

        from tui_core import parse_pro_stack_scan
        import pro_trial_stack

        payload = "EPLUS_PRO_STACK:" + json.dumps([
            {"product": product, "offer": "trial", "label": "97 months"}
        ])
        parsed = parse_pro_stack_scan(payload)
        self.assertEqual([product], [item["product"] for item in parsed])
        with patch.object(pro_trial_stack, "PRO_PRODUCTS", catalog.pro_trial_products), \
             patch.object(pro_trial_stack, "MAX_TRIALS", len(catalog.pro_trial_products)):
            self.assertEqual({product}, pro_trial_stack._parse_approved(product))

    def test_every_checkout_duration_has_a_checkout_sheet_pattern(self):
        for stage in CATALOG.checkout_stages:
            with self.subTest(step=stage.step):
                self.assertIn(stage.months, ultra0._DURATION_PATTERNS)


class ModulesUseCatalogTests(unittest.TestCase):
    def test_python_constants_are_derived_from_catalog(self):
        import macos_runner
        import multiline_ultra
        import offer_discovery
        import pro_trial_stack
        import pro_trials
        import tui_core

        self.assertEqual(pro_trials.PRO_PRODUCTS, CATALOG.pro_trial_products)
        # The Pro tab's approved checkout accepts exactly the catalog's trial products.
        self.assertEqual(pro_trial_stack.PRO_PRODUCTS, CATALOG.pro_trial_products)
        self.assertEqual(pro_trial_stack.MAX_TRIALS, len(CATALOG.pro_trial_products))
        self.assertEqual(pro_trials.PRO_PRODUCT, CATALOG.checkout_product)
        self.assertEqual(macos_runner.CHECKOUT_PRODUCT, CATALOG.checkout_product)
        self.assertEqual(macos_runner.STAGES, {
            s.step: (s.plan, s.offer_id, s.stack) for s in CATALOG.checkout_stages})
        self.assertEqual(offer_discovery._FIXED_IDS, CATALOG.fixed_offer_ids)
        self.assertEqual(offer_discovery._OPTIONAL_IDS, CATALOG.optional_offer_ids)
        self.assertEqual((multiline_ultra.BASE_SKU, multiline_ultra.GMAIL_SKU, multiline_ultra.ULTRA_SKU),
                         (CATALOG.plan_a_base, CATALOG.plan_a_gmail_addon, CATALOG.plan_a_ultra))
        self.assertEqual(tui_core.PRO_15_MONTH_PRODUCT, CATALOG.pro_15_month_product)

    def test_frida_hook_is_inert_until_catalog_values_are_injected(self):
        hook = (ROOT / "assets/frida/billing.js").read_text(encoding="utf-8")
        self.assertEqual(js_var(hook, "PRODUCTS"), [])
        self.assertEqual(js_var(hook, "STACK_PRODUCT"), "")
        self.assertIn("contains(STACK_PRODUCT)", hook)
        self.assertNotIn('"g1.', hook)

    def test_build_js_uses_catalog_for_each_checkout_plan(self):
        for stage in CATALOG.checkout_stages:
            with self.subTest(plan=stage.plan):
                script = ultra0.build_js(plan=stage.plan, list_only=True)
                self.assertEqual(js_var(script, "PRODUCTS"), [CATALOG.checkout_product])
                self.assertEqual(js_var(script, "PREFER"), stage.offer_id)
                self.assertEqual(js_var(script, "STACK_PRODUCT"), CATALOG.checkout_product)
                self.assertIn("var LIST_ONLY=true;", script)

    def test_build_js_legacy_and_plan_a_queries(self):
        expected = {
            "auto": list(CATALOG.legacy_queries["auto"]),
            "20x": list(CATALOG.legacy_queries["20x"]),
            "5x": list(CATALOG.legacy_queries["5x"]),
            "direct-ultra": list(CATALOG.legacy_queries["5x"]),
            "plana": [CATALOG.plan_a_base, CATALOG.plan_a_gmail_addon, CATALOG.plan_a_ultra],
        }
        for plan, products in expected.items():
            with self.subTest(plan=plan):
                script = ultra0.build_js(plan=plan)
                self.assertEqual(js_var(script, "PRODUCTS"), products)
                self.assertEqual(js_var(script, "PREFER"), "")

    def test_unknown_pro_plan_keeps_step_two_fallback(self):
        script = ultra0.build_js(plan="pro-unknown")
        self.assertEqual(js_var(script, "PREFER"), CATALOG.stage(2).offer_id)

    def test_set_products_fails_closed_when_hook_changes(self):
        with self.assertRaises(RuntimeError):
            ultra0.set_products("var NOTHING=1;", ["g1.example"])

    def test_checkout_term_patterns_follow_catalog_months(self):
        text = ("Google AI Pro Subscribe Today US$0.00 12-month free trial "
                "First renewal 2027-11-19 US$19.99/month")
        self.assertEqual(ultra0.assess_checkout_terms(text, "pro12").get("reason"),
                         "zero_today_and_duration_verified")
        # A 6-month step must not accept 12-month wording, and unknown plans never match.
        self.assertEqual(ultra0.assess_checkout_terms(text, "pro6").get("reason"),
                         "trial_duration_unverified")
        self.assertEqual(ultra0.assess_checkout_terms(text, "unknown").get("reason"),
                         "trial_duration_unverified")


class CatalogValidationTests(unittest.TestCase):
    def assertRejected(self, mutate):
        data = raw_catalog()
        mutate(data)
        with self.assertRaises(CatalogError):
            parse_catalog(data)

    def test_adding_trial_product_reaches_scan_and_stack_checkout_lists(self):
        data = raw_catalog()
        data["pro_trials"]["products"].append("g1.2tb.ai.24months_eft")
        catalog = parse_catalog(data)
        self.assertEqual(catalog.pro_trial_products[-1], "g1.2tb.ai.24months_eft")
        self.assertEqual(catalog.checkout_stages, CATALOG.checkout_stages)
        self.assertEqual(catalog.checkout_product, CATALOG.checkout_product)

    def test_catalog_only_product_and_offer_changes_reach_generated_script(self):
        data = raw_catalog()
        data["pro_checkout"]["product"] = "g1.2tb.ai.checkout_2027"
        data["pro_checkout"]["stages"][3]["offer_id"] = "6months-eft-ss-2027"
        catalog = parse_catalog(data)
        original_catalog = ultra0.SKUS
        try:
            ultra0.SKUS = catalog
            script = ultra0.build_js(plan="pro6c", list_only=True)
        finally:
            ultra0.SKUS = original_catalog
        self.assertEqual(js_var(script, "PRODUCTS"), [catalog.checkout_product])
        self.assertEqual(js_var(script, "PREFER"), catalog.offer_for_plan("pro6c"))
        self.assertEqual(js_var(script, "STACK_PRODUCT"), catalog.checkout_product)
        self.assertEqual(catalog.optional_offer_ids, {"6months-eft-ss-2027"})

    def test_identifier_format_boundaries(self):
        for product in ("g1.abc", "g1.a" + "b" * 127):
            data = raw_catalog()
            data["pro_trials"]["products"].append(product)
            self.assertIn(product, parse_catalog(data).pro_trial_products)
        for product in ("g1.a", "g1.ab", "g1.-ab", "g1.a" + "b" * 128):
            with self.subTest(product=product):
                self.assertRejected(
                    lambda d, p=product: d["pro_trials"]["products"].append(p)
                )
        for offer in ("A", "a" * 128):
            data = raw_catalog()
            data["pro_checkout"]["stages"][0]["offer_id"] = offer
            self.assertEqual(parse_catalog(data).stage(2).offer_id, offer)
        for offer in ("", "a" * 129):
            self.assertRejected(
                lambda d, o=offer: d["pro_checkout"]["stages"][0].__setitem__("offer_id", o)
            )

    def test_invalid_product_ids_are_rejected(self):
        self.assertRejected(lambda d: d["pro_trials"]["products"].append("com.example.sku"))
        self.assertRejected(lambda d: d["pro_trials"]["products"].append("g1.UPPER"))
        self.assertRejected(lambda d: d["pro_trials"]["products"].append(d["pro_trials"]["products"][0]))
        self.assertRejected(lambda d: d["pro_trials"].__setitem__("products", []))
        self.assertRejected(lambda d: d["pro_trials"].__setitem__(
            "products", ["g1.example.%d" % i for i in range(31)]))
        self.assertRejected(lambda d: d["pro_checkout"].__setitem__("product", "g1"))
        self.assertRejected(lambda d: d["plan_a"].__setitem__("ultra", d["plan_a"]["base"]))
        self.assertRejected(lambda d: d["legacy_queries"].pop("auto"))

    def test_paid_stage_contract_cannot_be_weakened(self):
        stages = lambda d: d["pro_checkout"]["stages"]  # noqa: E731
        self.assertRejected(lambda d: stages(d).pop())
        self.assertRejected(lambda d: stages(d).append(copy.deepcopy(stages(d)[-1]) | {"step": 6}))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("stack", True))
        self.assertRejected(lambda d: stages(d)[1].__setitem__("stack", False))
        self.assertRejected(lambda d: stages(d)[1].__setitem__("optional", True))
        self.assertRejected(lambda d: stages(d)[3].__setitem__("optional", False))
        self.assertRejected(lambda d: stages(d)[1].__setitem__("offer_id", stages(d)[0]["offer_id"]))
        self.assertRejected(lambda d: stages(d)[1].__setitem__("plan", "pro12"))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("plan", "auto"))
        for index in range(4):
            self.assertRejected(
                lambda d, i=index: stages(d)[i].__setitem__("plan", "pro99")
            )
        self.assertRejected(lambda d: stages(d)[0].__setitem__("offer_id", "bad offer"))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("step", "2"))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("months", 0))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("months", 24))
        for index, wrong_months in enumerate((6, 12, 12, 12)):
            self.assertRejected(
                lambda d, i=index, m=wrong_months: stages(d)[i].__setitem__("months", m)
            )
        self.assertRejected(lambda d: d.__setitem__("schema_version", 2))

    def test_missing_or_corrupt_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(CatalogError):
                load_catalog(Path(directory) / "missing.json")
            broken = Path(directory) / "broken.json"
            broken.write_text("{not json", encoding="utf-8")
            with self.assertRaises(CatalogError):
                load_catalog(broken)


if __name__ == "__main__":
    unittest.main()
