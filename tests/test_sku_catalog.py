"""Offline checks for the shared SKU catalog; no Android, Frida or billing."""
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
    def test_retired_checkout_catalog_is_absent(self):
        self.assertNotIn("pro_checkout", raw_catalog())
        self.assertFalse(hasattr(CATALOG, "checkout_stages"))
        self.assertFalse(hasattr(CATALOG, "checkout_product"))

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
        self.assertIn(CATALOG.pro_reference_product, products)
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
        self.assertEqual(pro_trials.PRO_PRODUCT, CATALOG.pro_reference_product)
        self.assertFalse(hasattr(macos_runner, "STAGES"))
        self.assertFalse(hasattr(macos_runner, "CHECKOUT_PRODUCT"))
        self.assertFalse(hasattr(offer_discovery, '_FIXED_IDS'))
        self.assertEqual((multiline_ultra.BASE_SKU, multiline_ultra.GMAIL_SKU, multiline_ultra.ULTRA_SKU),
                         (CATALOG.plan_a_base, CATALOG.plan_a_gmail_addon, CATALOG.plan_a_ultra))
        self.assertEqual(tui_core.PRO_15_MONTH_PRODUCT, CATALOG.pro_15_month_product)

    def test_frida_hook_is_read_only(self):
        hook = (ROOT / "assets/frida/billing.js").read_text(encoding="utf-8")
        self.assertEqual(js_var(hook, "PRODUCTS"), [])
        self.assertIn("var LIST_ONLY=true;", hook)
        self.assertNotIn("launchBillingFlow", hook)
        self.assertNotIn("getOfferToken", hook)

    def test_build_js_uses_reference_product_for_diagnostics(self):
        script = ultra0.build_js(plan="pro", list_only=True)
        self.assertEqual(js_var(script, "PRODUCTS"), [CATALOG.pro_reference_product])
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
                self.assertIn("var LIST_ONLY=true;", script)

    def test_retired_and_unknown_plans_fail_closed(self):
        for plan in ("pro12", "pro6", "pro6b", "pro6c", "pro-unknown"):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                ultra0.build_js(plan=plan)

    def test_set_products_fails_closed_when_hook_changes(self):
        with self.assertRaises(RuntimeError):
            ultra0.set_products("var NOTHING=1;", ["g1.example"])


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
        self.assertEqual(catalog.pro_reference_product, CATALOG.pro_reference_product)

    def test_reference_product_must_be_in_scan_list(self):
        data = raw_catalog()
        data["pro_trials"]["reference_product"] = "g1.example.absent"
        with self.assertRaises(CatalogError):
            parse_catalog(data)

    def test_ultra_catalog_contains_30tb_and_20tb_plans(self):
        products = dict(CATALOG.ultra_monthly_products)
        self.assertEqual(set(products), {"30 TB", "20 TB"})
        self.assertEqual(products["30 TB"], CATALOG.plan_a_ultra)
        self.assertNotEqual(products["20 TB"], products["30 TB"])
        self.assertRejected(lambda d: d["ultra_monthly"]["products"].pop("20 TB"))
        self.assertRejected(lambda d: d["ultra_monthly"]["products"].update({"30 TB": "g1.synthetic.invalidbinding"}))
        self.assertRejected(lambda d: d["ultra_monthly"]["products"].update({"20 TB": CATALOG.plan_a_ultra}))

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

    def test_invalid_product_ids_are_rejected(self):
        self.assertRejected(lambda d: d["pro_trials"]["products"].append("com.example.sku"))
        self.assertRejected(lambda d: d["pro_trials"]["products"].append("g1.UPPER"))
        self.assertRejected(lambda d: d["pro_trials"]["products"].append(d["pro_trials"]["products"][0]))
        self.assertRejected(lambda d: d["pro_trials"].__setitem__("products", []))
        self.assertRejected(lambda d: d["pro_trials"].__setitem__(
            "products", ["g1.example.%d" % i for i in range(31)]))
        self.assertRejected(lambda d: d["pro_trials"].__setitem__("reference_product", "g1"))
        self.assertRejected(lambda d: d["plan_a"].__setitem__("ultra", d["plan_a"]["base"]))
        self.assertRejected(lambda d: d["legacy_queries"].pop("auto"))

    def test_catalog_rejects_retired_checkout_configuration(self):
        self.assertRejected(lambda d: d.__setitem__("pro_checkout", {}))

    def test_schema_version_requires_the_supported_integer(self):
        for version in (True, 1.0, "1", 2):
            with self.subTest(version=version):
                self.assertRejected(lambda d: d.__setitem__("schema_version", version))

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
