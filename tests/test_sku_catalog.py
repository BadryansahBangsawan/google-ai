"""Offline checks for the shared SKU catalog; no Android, Frida or billing."""
import copy
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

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
        self.assertEqual(CATALOG.checkout_product, "g1.2tb.ai.subs_variant")
        self.assertEqual(
            [(s.step, s.plan, s.offer_id, s.stack, s.optional, s.months) for s in CATALOG.checkout_stages],
            [(2, "pro12", "12months-eft", False, False, 12),
             (3, "pro6", "6months-eft", True, False, 6),
             (4, "pro6b", "6months-eft-2", True, False, 6),
             (5, "pro6c", "6months-eft-ss-2026", True, True, 6)])

    def test_plan_a_and_legacy_products_are_unchanged(self):
        self.assertEqual((CATALOG.plan_a_base, CATALOG.plan_a_gmail_addon, CATALOG.plan_a_ultra),
                         ("g1.30gb", "g1.workspace_addon", "g1.ai.pro"))
        self.assertEqual(dict(CATALOG.legacy_queries), {
            "auto": ("g1.play.20tb", "g1.play.ai.pro", "g1.30tb"),
            "20x": ("g1.play.ai.pro", "g1.ai.pro", "g1.30tb"),
            "5x": ("g1.play.20tb",),
        })

    def test_scan_list_is_valid_and_includes_checkout_product(self):
        products = CATALOG.pro_trial_products
        self.assertLessEqual(len(products), sku_catalog.MAX_SCAN_PRODUCTS)
        self.assertEqual(len(products), len(set(products)))
        self.assertIn(CATALOG.checkout_product, products)
        self.assertIn(CATALOG.pro_15_month_product, products)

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
        self.assertEqual(offer_discovery._FIXED_IDS, {"12months-eft", "6months-eft", "6months-eft-2"})
        self.assertEqual(offer_discovery._OPTIONAL_IDS, {"6months-eft-ss-2026"})
        self.assertEqual((multiline_ultra.BASE_SKU, multiline_ultra.GMAIL_SKU, multiline_ultra.ULTRA_SKU),
                         (CATALOG.plan_a_base, CATALOG.plan_a_gmail_addon, CATALOG.plan_a_ultra))
        self.assertEqual(tui_core.PRO_15_MONTH_PRODUCT, CATALOG.pro_15_month_product)

    def test_frida_hook_defaults_match_catalog(self):
        hook = (ROOT / "assets/frida/billing.js").read_text(encoding="utf-8")
        self.assertEqual(js_var(hook, "PRODUCTS"), list(CATALOG.legacy_queries["auto"]))
        self.assertEqual(js_var(hook, "STACK_PRODUCT"), CATALOG.checkout_product)
        self.assertIn("contains(STACK_PRODUCT)", hook)
        self.assertNotIn('contains("g1.', hook)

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

    def test_changing_an_offer_id_updates_every_consumer_view(self):
        data = raw_catalog()
        data["pro_checkout"]["stages"][3]["offer_id"] = "6months-eft-ss-2027"
        catalog = parse_catalog(data)
        self.assertEqual(catalog.offer_for_plan("pro6c"), "6months-eft-ss-2027")
        self.assertEqual(catalog.optional_offer_ids, {"6months-eft-ss-2027"})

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
        self.assertRejected(lambda d: stages(d)[0].__setitem__("offer_id", "bad offer"))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("step", "2"))
        self.assertRejected(lambda d: stages(d)[0].__setitem__("months", 0))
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
