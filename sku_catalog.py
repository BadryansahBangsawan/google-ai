"""Single source of truth for Google Play product (SKU) and offer IDs.

The data lives in ``assets/catalog/sku_catalog.json``. This module only reads
and strictly validates it; it never touches Android, Frida, billing or
accounts. An invalid catalog raises :class:`CatalogError` at import time so
that callers fail closed instead of querying or buying the wrong product.

Products in ``pro_trials`` are scanned by ``pro_trials.py`` (read-only) and
can be bought through the dashboard Pro tab (``pro_trial_stack.py --launch``)
after explicit approval of a fresh zero-priced observation. Paid
Steps 2-5 keep their fixed numeric contract and every existing account,
offer ID and zero-price check in the engine still applies.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from types import MappingProxyType
from typing import Mapping

from sku_check_core import ID_RE, SKU_RE

CATALOG_PATH = Path(__file__).resolve().parent / "assets" / "catalog" / "sku_catalog.json"
SCHEMA_VERSION = 1
# tui_core.parse_pro_stack_scan accepts at most 30 rows.
MAX_SCAN_PRODUCTS = 30
CHECKOUT_STEPS = (2, 3, 4, 5)
# These names and durations are part of the public CLI and checkout contracts.
CHECKOUT_PLANS = ("pro12", "pro6", "pro6b", "pro6c")
CHECKOUT_MONTHS = (12, 6, 6, 6)
PLAN_RE = re.compile(r"^pro[a-z0-9]{1,16}$")
NAME_RE = re.compile(r"^[A-Za-z0-9 +\-]{1,60}$")
MARKER_RE = re.compile(r"^[a-z0-9._-]{1,16}$")
LEGACY_QUERY_PLANS = ("auto", "20x", "5x")


class CatalogError(ValueError):
    """The SKU catalog is missing or does not match the expected schema."""


@dataclass(frozen=True)
class CheckoutStage:
    step: int
    plan: str
    offer_id: str
    stack: bool
    months: int
    optional: bool
    name: str


@dataclass(frozen=True)
class SkuCatalog:
    pro_trial_products: tuple[str, ...]
    checkout_product: str
    checkout_stages: tuple[CheckoutStage, ...]
    plan_a_base: str
    plan_a_gmail_addon: str
    plan_a_ultra: str
    legacy_queries: Mapping[str, tuple[str, ...]]
    ultra_product_markers: tuple[str, ...]
    pro_15_month_product: str

    @property
    def checkout_plans(self) -> tuple[str, ...]:
        return tuple(stage.plan for stage in self.checkout_stages)

    @property
    def fixed_offer_ids(self) -> frozenset[str]:
        """Offer IDs owned by the required Steps 2-4."""
        return frozenset(s.offer_id for s in self.checkout_stages if not s.optional)

    @property
    def optional_offer_ids(self) -> frozenset[str]:
        """Offer IDs owned by the optional Step 5."""
        return frozenset(s.offer_id for s in self.checkout_stages if s.optional)

    def stage(self, step: int) -> CheckoutStage:
        for stage in self.checkout_stages:
            if stage.step == step:
                return stage
        raise KeyError(step)

    def offer_for_plan(self, plan: str) -> str | None:
        for stage in self.checkout_stages:
            if stage.plan == plan:
                return stage.offer_id
        return None


def _section(data: dict, key: str) -> dict:
    value = data.get(key)
    if not isinstance(value, dict):
        raise CatalogError(f"'{key}' must be an object")
    return value


def _sku(value: object, where: str) -> str:
    if not isinstance(value, str) or not SKU_RE.fullmatch(value):
        raise CatalogError(f"{where}: invalid product ID {value!r} (expected g1.<letters/digits/._->)")
    return value


def _sku_list(value: object, where: str, limit: int) -> tuple[str, ...]:
    if not isinstance(value, list) or not 1 <= len(value) <= limit:
        raise CatalogError(f"{where}: must be a list of 1 to {limit} product IDs")
    items = tuple(_sku(item, where) for item in value)
    if len(set(items)) != len(items):
        raise CatalogError(f"{where}: duplicate product ID")
    return items


def _bool(value: object, where: str) -> bool:
    if not isinstance(value, bool):
        raise CatalogError(f"{where}: must be true or false")
    return value


def _stages(section: dict) -> tuple[CheckoutStage, ...]:
    raw = section.get("stages")
    if not isinstance(raw, list):
        raise CatalogError("pro_checkout.stages must be a list")
    stages = []
    for index, row in enumerate(raw):
        where = f"pro_checkout.stages[{index}]"
        if not isinstance(row, dict):
            raise CatalogError(f"{where}: must be an object")
        step, months = row.get("step"), row.get("months")
        plan, offer, name = row.get("plan"), row.get("offer_id"), row.get("name")
        if type(step) is not int:
            raise CatalogError(f"{where}.step must be an integer")
        if not isinstance(plan, str) or not PLAN_RE.fullmatch(plan):
            raise CatalogError(f"{where}.plan must look like 'pro12'")
        if not isinstance(offer, str) or not ID_RE.fullmatch(offer):
            raise CatalogError(f"{where}.offer_id is not a valid offer ID")
        if type(months) is not int or not 1 <= months <= 36:
            raise CatalogError(f"{where}.months must be an integer between 1 and 36")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            raise CatalogError(f"{where}.name must be 1-60 plain characters")
        stack = _bool(row.get("stack"), f"{where}.stack")
        optional = _bool(row.get("optional"), f"{where}.optional")
        # Fixed safety contract: Step 2 is the only new subscription, every
        # later step updates an existing one, and only Step 5 is optional.
        if stack != (step != 2):
            raise CatalogError(f"{where}: only Step 2 may use stack=false")
        if optional != (step == 5):
            raise CatalogError(f"{where}: only Step 5 may be optional")
        stages.append(CheckoutStage(step, plan, offer, stack, months, optional, name))
    if tuple(stage.step for stage in stages) != CHECKOUT_STEPS:
        raise CatalogError("pro_checkout.stages must define Steps 2, 3, 4 and 5 in order")
    for stage, expected_plan, expected_months in zip(
            stages, CHECKOUT_PLANS, CHECKOUT_MONTHS):
        if stage.plan != expected_plan:
            raise CatalogError(
                f"pro_checkout Step {stage.step}.plan must remain {expected_plan!r}"
            )
        if stage.months != expected_months:
            raise CatalogError(
                f"pro_checkout Step {stage.step}.months must remain {expected_months}"
            )
    for attribute in ("plan", "offer_id"):
        values = [getattr(stage, attribute) for stage in stages]
        if len(set(values)) != len(values):
            raise CatalogError(f"pro_checkout.stages: duplicate {attribute}")
    return tuple(stages)


def parse_catalog(data: object) -> SkuCatalog:
    """Validate decoded JSON and return an immutable catalog."""
    if not isinstance(data, dict):
        raise CatalogError("Catalog root must be an object")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise CatalogError(f"Unsupported schema_version; expected {SCHEMA_VERSION}")

    scan = _section(data, "pro_trials")
    checkout = _section(data, "pro_checkout")
    plan_a = _section(data, "plan_a")
    legacy = _section(data, "legacy_queries")
    display = _section(data, "display")

    plan_a_skus = tuple(_sku(plan_a.get(key), f"plan_a.{key}") for key in ("base", "gmail_addon", "ultra"))
    if len(set(plan_a_skus)) != 3:
        raise CatalogError("plan_a: base, gmail_addon and ultra must differ")

    markers = display.get("ultra_product_markers")
    if (not isinstance(markers, list) or not markers
            or not all(isinstance(m, str) and MARKER_RE.fullmatch(m) for m in markers)):
        raise CatalogError("display.ultra_product_markers must be a list of short lowercase strings")

    return SkuCatalog(
        pro_trial_products=_sku_list(scan.get("products"), "pro_trials.products", MAX_SCAN_PRODUCTS),
        checkout_product=_sku(checkout.get("product"), "pro_checkout.product"),
        checkout_stages=_stages(checkout),
        plan_a_base=plan_a_skus[0],
        plan_a_gmail_addon=plan_a_skus[1],
        plan_a_ultra=plan_a_skus[2],
        legacy_queries=MappingProxyType({
            plan: _sku_list(legacy.get(plan), f"legacy_queries.{plan}", 10)
            for plan in LEGACY_QUERY_PLANS
        }),
        ultra_product_markers=tuple(markers),
        pro_15_month_product=_sku(display.get("pro_15_month_product"), "display.pro_15_month_product"),
    )


def load_catalog(path: Path | str = CATALOG_PATH) -> SkuCatalog:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise CatalogError(f"Cannot read SKU catalog {path}: {error}") from error
    try:
        data = json.loads(text)
    except ValueError as error:
        raise CatalogError(f"SKU catalog {path} is not valid JSON: {error}") from error
    return parse_catalog(data)


CATALOG = load_catalog()
