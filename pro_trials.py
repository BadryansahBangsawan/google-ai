#!/usr/bin/env python3
"""Read-only inspection of the toolkit's existing Google AI Pro product.

No checkout, purchase tokens, account switching or hidden SKU enumeration.
"""
from __future__ import annotations

import argparse
import re
import subprocess

from device_diagnostics import locate_adb
from device_selector import online_serials

from sku_check_core import render_result, sanitize_offers
from sku_check_runner import check_skus

PRO_PRODUCT = "g1.2tb.ai.subs_variant"
OBSERVATION_STATUSES = {"observed", "no_offers", "not_returned", "unusable_metadata"}
ERROR_STATUSES = {"device_not_ready", "billing_unavailable", "timeout", "query_error", "cancelled"}


def render_pro_trials(result: dict | None) -> str:
    """Show only observed zero-price introductory phases, not eligibility."""
    result = result if isinstance(result, dict) else {}
    status = result.get("status")
    if not isinstance(status, str) or status not in OBSERVATION_STATUSES | ERROR_STATUSES:
        status = "query_error"
    items = result.get("items")
    rows = items if status == "observed" and isinstance(items, list) else []
    clean = sanitize_offers(rows, [PRO_PRODUCT],
                            truncated=result.get("truncated") is True)
    trials = [row for row in clean["items"]
              if row["phases"][0]["price_amount_micros"] == "0"]
    clean["items"] = trials
    # Preserve the original status without claiming a missing result means
    # ineligibility. Do not display invented missing-product classifications.
    clean["status"] = status
    for key in ("missing_skus", "no_offer_skus", "unusable_skus"):
        clean[key] = []
    lines = ["GOOGLE AI PRO - READ-ONLY TRIAL METADATA",
             f"Observed zero-price first phases: {len(trials)}"]
    if status == "observed" and not trials:
        lines.append("No validated zero-price introductory phases in this observation.")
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


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Inspect Google AI Pro trial metadata; no checkout")
    parser.add_argument("--serial", required=True, help="Explicit connected Android device")
    args = parser.parse_args(argv)
    result = check_skus(args.serial, [PRO_PRODUCT])
    print(render_pro_trials(result))
    return 0 if result.get("status") in OBSERVATION_STATUSES else 1


if __name__ == "__main__":
    raise SystemExit(main())
