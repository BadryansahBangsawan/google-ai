"""Experimental one-checkout Ultra review. No automatic Subscribe action."""
from __future__ import annotations

import argparse
import hashlib
import json
import re

from sku_catalog import CATALOG
from pro_trial_stack import _open_bridge, _close_blocking_apps

ULTRA = CATALOG.plan_a_ultra
ULTRA_LABELS = {sku: label for label, sku in CATALOG.ultra_monthly_products.items()}
WARNING = ("EXPERIMENTAL · PAID Ultra (not free). Google Play may reject offers or charge "
           "the full local price. Refunds are not guaranteed; review price and renewal. "
           "Use only offers you are eligible for.")
SCAN = "EPLUS_ULTRA_SCAN:"
LAUNCHED = "EPLUS_ULTRA_LAUNCHED"
CHANGED = "EPLUS_ULTRA_CHANGED"
ACCOUNT = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
SERIAL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,89}")


def phases(row):
    """Require real numeric price, local display price, currency, and period."""
    result = []
    values = row.get("phases")
    if not isinstance(values, list) or not 1 <= len(values) <= 10:
        raise ValueError("Invalid price phases")
    for phase in values:
        amount = phase.get("micros")
        if isinstance(amount, bool) or not re.fullmatch(r"[0-9]{1,20}", str(amount)):
            raise ValueError("Invalid price")
        formatted, currency, period = (phase.get(k) for k in ("formatted", "currency", "period"))
        if (not isinstance(formatted, str) or not 1 <= len(formatted) <= 64
                or any(ord(c) < 32 for c in formatted)
                or not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency)
                or not isinstance(period, str) or not re.fullmatch(r"P[0-9YMWD]{1,20}", period)):
            raise ValueError("Missing local price or period")
        result.append({"micros": int(amount), "formatted": formatted, "currency": currency, "period": period})
    return result


def select_offers(rows, product=ULTRA):
    """Only observed offers; Ultra must be a unique regular paid monthly offer."""
    if product not in ULTRA_LABELS or not isinstance(rows, list):
        raise ValueError("Invalid catalog")
    safe = []
    for row in rows:
        if not isinstance(row, dict) or row.get("product") != product:
            continue
        if not isinstance(row.get("token"), str) or not row["token"]:
            continue
        try:
            price = phases(row)
        except (ValueError, TypeError, AttributeError):
            continue
        offer = row.get("id") or "(base)"
        if not isinstance(offer, str) or len(offer) > 80 or any(ord(c) < 32 for c in offer):
            continue
        safe.append({**row, "id": offer, "phases": price})
    ultras = [r for r in safe if r["product"] == product and len(r["phases"]) == 1
              and r["phases"][0]["period"] == "P1M" and r["phases"][0]["micros"] > 0]
    if len(ultras) != 1:
        raise ValueError("No unambiguous paid Ultra monthly offer")
    # Only accept ordinary independently eligible Ultra purchases; the source
    # archive's mixed trial bundle is not established as a supported combination.
    return ultras


def public_rows(rows):
    return [{"product": r["product"], "offer": r["id"], "phases": r["phases"]} for r in rows]


def approval_digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":")).encode()).hexdigest()


def parse_scan(output):
    for line in reversed(str(output).splitlines()):
        if line.startswith(SCAN):
            try:
                data = json.loads(line[len(SCAN):])
                if not isinstance(data, list) or len(data) != 1:
                    return None
                row = data[0]
                if row.get("product") not in ULTRA_LABELS or not isinstance(row.get("offer"), str):
                    return None
                price = phases(row)
                if len(price) != 1 or price[0]["period"] != "P1M" or price[0]["micros"] <= 0:
                    return None
                return [{"product": row["product"], "offer": row["offer"], "phases": price}]
            except (ValueError, TypeError, AttributeError):
                return None
    return None


def review_text(rows, account):
    price = rows[0]["phases"][0]
    label = ULTRA_LABELS[rows[0]["product"]]
    return (f"{WARNING}\n\nAccount: {account}\nUltra {label}: "
            f"{price['formatted']} ({price['currency']}) per month.\n"
            "The Play checkout is authoritative for today's charge and renewal date. "
            "Continue only opens checkout; you must confirm in Google Play yourself.")


def run(serial, account, *, product=ULTRA, approved=None, bridge_factory=_open_bridge, prepare=None):
    if product not in ULTRA_LABELS or not SERIAL.fullmatch(serial) or not ACCOUNT.fullmatch(account):
        return 1
    try:
        if prepare:
            prepare(serial)
        with bridge_factory(serial, account) as bridge:
            rows = select_offers(bridge.query([product]), product)
            public = public_rows(rows)
            if approved is None:
                print(SCAN + json.dumps(public, ensure_ascii=True))
                return 0
            if approved != approval_digest(public):
                print(CHANGED)
                return 2
            row = rows[0]
            result = bridge.launch({"action": "launch", "stage": "ultra-single-checkout",
                                    "oldToken": "", "items": [{"product": product,
                                    "offerToken": row["token"], "keep": False}],
                                    "expectedProducts": [product]}) or {}
            if type(result.get("code")) not in (int, str) or result["code"] not in (0, "0"):
                return 1
            print(LAUNCHED)
            return 0
    except Exception:
        # Never print raw bridge exceptions or offer tokens.
        print("[X] Ultra offer or checkout could not be verified.")
        return 1


def main():
    parser = argparse.ArgumentParser(description=WARNING)
    parser.add_argument("--serial", required=True)
    parser.add_argument("--account", required=True)
    parser.add_argument("--product", choices=tuple(ULTRA_LABELS), default=ULTRA)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--scan", action="store_true")
    mode.add_argument("--approve", metavar="REVIEW_DIGEST")
    args = parser.parse_args()
    if args.approve is not None and not re.fullmatch(r"[0-9a-f]{64}", args.approve):
        parser.error("Invalid review digest")
    return run(args.serial, args.account, product=args.product, approved=args.approve, prepare=_close_blocking_apps)


if __name__ == "__main__":
    raise SystemExit(main())
