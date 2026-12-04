#!/usr/bin/env python3
"""Read-only inspection of Google AI Pro trial metadata.

Uses a fixed list of product IDs for metadata queries only.
"""
from __future__ import annotations

import argparse
import re
import subprocess

from device_diagnostics import locate_adb
from device_selector import online_serials

from sku_check_core import MAX_OFFERS, MAX_SKUS, render_result, sanitize_offers
from sku_check_runner import check_skus

PRO_PRODUCT = "g1.2tb.ai.subs_variant"
# Product IDs from the Pro trial archive. The scanner uses its own read-only runner.
PRO_PRODUCTS = (
    "g1.2tb.ai.18months_eft",
    "g1.2tb.ai.15months_eft",
    "g1.2tb.ai.12months_eft",
    "g1.2tb.ai.9months_eft",
    "g1.2tb.ai.6months_eft",
    "g1.2tb.ai.4months_eft",
    "g1.2tb.ai.3months_eft",
    "g1.2tb.ai.2months_eft",
    "g1.2tb.ai.1month_eft",
    PRO_PRODUCT,
    "g1.5tb.ai.12months_eft",
    "g1.5tb.ai.6months_eft",
    "g1.30tb.ai.12months_eft",
    "g1.play.2tb.ai",
    "g1.play.2tb.ai.student",
    "g1.play.ai",
    "g1.ai.2tb.12months_eft",
    "g1.ai.5tb.12months_eft",
    "g1.gemini.2tb.12months_eft",
)
OBSERVATION_STATUSES = {"observed", "no_offers", "not_returned", "unusable_metadata"}
ERROR_STATUSES = {"device_not_ready", "billing_unavailable", "timeout", "query_error", "cancelled"}
PERIOD_PARTS = re.compile(r"(\d+)([YMWD])")
NOMINAL_DAYS = {"Y": 365, "M": 30, "W": 7, "D": 1}


def product_batches():
    for start in range(0, len(PRO_PRODUCTS), MAX_SKUS):
        yield list(PRO_PRODUCTS[start:start + MAX_SKUS])


def introductory_period_order(offer: dict) -> int | float:
    """Sort mixed calendar periods while preserving the reported units in the display."""
    period = offer["phases"][0]["billing_period"]
    try:
        return sum(int(amount) * NOMINAL_DAYS[unit] for amount, unit in PERIOD_PARTS.findall(period))
    except ValueError:
        return float("inf")


def render_pro_trials(result: dict | None) -> str:
    """Show only observed zero-price introductory phases, not eligibility."""
    result = result if isinstance(result, dict) else {}
    status = result.get("status")
    if not isinstance(status, str) or status not in OBSERVATION_STATUSES | ERROR_STATUSES:
        status = "query_error"
    items = result.get("items")
    rows = items if status == "observed" and isinstance(items, list) else []
    trials = []
    truncated = result.get("truncated") is True
    for products in product_batches():
        batch_rows = [row for row in rows if isinstance(row, dict) and row.get("sku") in products]
        cleaned = sanitize_offers(batch_rows, products)
        trials.extend(row for row in cleaned["items"]
                      if row["phases"][0]["price_amount_micros"] == "0")
        truncated |= cleaned["truncated"]
    trials.sort(key=introductory_period_order)
    clean = {"status": status, "items": trials, "truncated": truncated or len(trials) > MAX_OFFERS}
    lines = ["GOOGLE AI PRO - READ-ONLY TRIAL METADATA",
             f"Observed zero-price first phases: {len(trials)}"]
    if result.get("products_checked") == len(PRO_PRODUCTS):
        lines.append(f"Pro product IDs checked: {len(PRO_PRODUCTS)}")
    if status == "observed" and not trials:
        lines.append("No validated zero-price introductory phases in this observation.")
    if trials:
        lines.append("Order: shortest introductory billing period first.")
    lines.extend([render_result(clean),
                  "Periods are individual billing phases, not additive subscription months.",
                  "Check the actual offer and future charges in Google One or Google Play."])
    return "\n".join(lines)


OFFICIAL_PAGES = {
    "enroll": "https://one.google.com/",
    "subscriptions": "https://play.google.com/store/account/subscriptions",
}
SERIAL_RE = re.compile(r"[A-Za-z0-9._:/-]{1,90}")


def open_official_page(serial: str, action: str) -> str:
    """Open a fixed official destination on the explicitly selected device.

    This is an Android navigation action, not a billing request. The official
    UI owns offer eligibility, account selection, purchase and cancellation.
    """
    if action not in OFFICIAL_PAGES or not isinstance(serial, str) or not SERIAL_RE.fullmatch(serial):
        return "invalid_request"
    try:
        adb = locate_adb()
        if not adb:
            return "missing_adb"
        if serial not in online_serials(adb):
            return "device_offline"
        result = subprocess.run(
            [adb, "-s", serial, "shell", "am", "start", "-W", "-a",
             "android.intent.action.VIEW", "-d", OFFICIAL_PAGES[action]],
            capture_output=True, encoding="utf-8", errors="replace",
            timeout=20, check=False,
        )
        if result.returncode == 0 and "Status: ok" in result.stdout.splitlines():
            return "opened"
    except (OSError, RuntimeError, subprocess.SubprocessError):
        pass
    return "launch_failed"


def scan_pro_trials(serial: str) -> dict:
    """Read bounded batches and discard results if any query fails."""
    items = []
    statuses = set()
    truncated = False
    for products in product_batches():
        result = check_skus(serial, products)
        status = result["status"]
        if status not in OBSERVATION_STATUSES:
            return result
        statuses.add(status)
        items.extend(result.get("items", []))
        truncated |= result.get("truncated") is True

    status = next(status for status in (
        "observed", "unusable_metadata", "no_offers", "not_returned",
    ) if status in statuses)
    return {"status": status, "items": items, "truncated": truncated,
            "products_checked": len(PRO_PRODUCTS)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Inspect Google AI Pro trial metadata; no checkout")
    parser.add_argument("--serial", required=True, help="Explicit connected Android device")
    args = parser.parse_args(argv)
    result = scan_pro_trials(args.serial)
    print(render_pro_trials(result))
    return 0 if result.get("status") in OBSERVATION_STATUSES else 1


if __name__ == "__main__":
    raise SystemExit(main())
