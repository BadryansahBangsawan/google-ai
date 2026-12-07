"""Ultra one-shot bundle checkout: Pro free trials + one paid Ultra, reviewed.

Mirrors the source archive's ``ultra_stack.py`` flow:

* query the 17 Pro trial candidates plus the selected Ultra product;
* keep trials whose FIRST pricing phase is $0, excluding 15/18-month offers
  both by product ID and by computed period (either would fail the whole
  Play checkout);
* sort trials shortest-first and append the single paid Ultra offer LAST;
* open ONE Google Play checkout with every item, in that order.

Scan opens no checkout. Continue re-queries everything and only launches
when the freshly observed bundle matches the reviewed digest exactly.
No automatic Subscribe action: the user confirms in Google Play.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re

from sku_catalog import CATALOG
from pro_trial_stack import _open_bridge, _close_blocking_apps, period_to_months

ULTRA = CATALOG.plan_a_ultra
ULTRA_LABELS = {sku: label for label, sku in CATALOG.ultra_monthly_products.items()}
# The archive never queries the 15/18-month trial products, and also drops
# any offer whose computed period is 15 or 18 months as a second safeguard.
EXCLUDED_TRIAL_PRODUCTS = frozenset({
    "g1.2tb.ai.15months_eft",
    "g1.2tb.ai.18months_eft",
})
EXCLUDED_MONTHS = frozenset({15.0, 18.0})
TRIAL_PRODUCTS = tuple(product for product in CATALOG.pro_trial_products
                       if product not in EXCLUDED_TRIAL_PRODUCTS)
# The refunds phrase comes first so it stays on one rendered line in the
# approval modal; the terminal preview checks for it verbatim.
WARNING = ("Refunds are not guaranteed. EXPERIMENTAL · PAID Ultra (not free). "
           "Google Play may reject offers or charge the full local price. "
           "Review price and renewal; use only offers you are eligible for.")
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


def _safe_offer(row):
    """Return a normalized row with validated phases, or None."""
    if not isinstance(row, dict):
        return None
    if not isinstance(row.get("token"), str) or not row["token"]:
        return None
    try:
        price = phases(row)
    except (ValueError, TypeError, AttributeError):
        return None
    offer = row.get("id") or "(base)"
    if not isinstance(offer, str) or len(offer) > 80 or any(ord(c) < 32 for c in offer):
        return None
    return {"product": row.get("product"), "id": offer, "token": row["token"], "phases": price}


def select_offers(rows, product=ULTRA):
    """Build the archive bundle: $0-first-phase trials sorted shortest-first,
    then exactly one unambiguous paid monthly Ultra offer, last.

    Trials are dropped when their first phase is not $0, their period is
    unknown, or their period is 15/18 months. One offer is kept per product.
    Raises ValueError when no unique paid Ultra offer is observed.
    """
    if product not in ULTRA_LABELS or not isinstance(rows, list):
        raise ValueError("Invalid catalog")
    trials, ultras, seen = [], [], set()
    for row in rows:
        safe = _safe_offer(row)
        if safe is None:
            continue
        prod = safe["product"]
        if prod == product:
            if len(safe["phases"]) == 1 and safe["phases"][0]["period"] == "P1M" \
                    and safe["phases"][0]["micros"] > 0:
                ultras.append({**safe, "months": 1.0})
            continue
        if prod not in TRIAL_PRODUCTS or prod in seen:
            continue
        first = safe["phases"][0]
        months = period_to_months(first["period"])
        if first["micros"] != 0 or months <= 0:
            continue
        if any(abs(months - excluded) < 0.01 for excluded in EXCLUDED_MONTHS):
            continue
        seen.add(prod)
        trials.append({**safe, "months": months})
    if len(ultras) != 1:
        raise ValueError("No unambiguous paid Ultra monthly offer")
    trials.sort(key=lambda item: (item["months"], item["product"]))
    return trials + ultras


# Descriptive alias: this selector returns the full bundle.
select_bundle = select_offers


def query_products(product=ULTRA):
    """Products queried for one bundle scan, in the archive's order."""
    return list(TRIAL_PRODUCTS) + [product]


def public_rows(rows):
    return [{"product": r["product"], "offer": r["id"], "phases": r["phases"],
             "months": round(r["months"], 2)} for r in rows]


def approval_digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=True,
                                     separators=(",", ":")).encode()).hexdigest()


def _validate_public(row, *, ultra):
    if not isinstance(row, dict) or not isinstance(row.get("offer"), str):
        return None
    try:
        price = phases(row)
    except (ValueError, TypeError, AttributeError):
        return None
    months = period_to_months(price[0]["period"])
    if ultra:
        if len(price) != 1 or price[0]["period"] != "P1M" or price[0]["micros"] <= 0:
            return None
        months = 1.0
    else:
        if price[0]["micros"] != 0 or months <= 0:
            return None
        if any(abs(months - excluded) < 0.01 for excluded in EXCLUDED_MONTHS):
            return None
    return {"product": row["product"], "offer": row["offer"], "phases": price,
            "months": round(months, 2)}


def parse_scan(output):
    for line in reversed(str(output).splitlines()):
        if line.startswith(SCAN):
            try:
                data = json.loads(line[len(SCAN):])
                if not isinstance(data, list) or not 1 <= len(data) <= len(TRIAL_PRODUCTS) + 1:
                    return None
                ultra_row = data[-1]
                if not isinstance(ultra_row, dict) or ultra_row.get("product") not in ULTRA_LABELS:
                    return None
                ultra = _validate_public(ultra_row, ultra=True)
                if ultra is None:
                    return None
                trials, seen, last_months = [], set(), 0.0
                for raw in data[:-1]:
                    if not isinstance(raw, dict) or raw.get("product") not in TRIAL_PRODUCTS \
                            or raw.get("product") in seen:
                        return None
                    trial = _validate_public(raw, ultra=False)
                    if trial is None or trial["months"] < last_months:
                        return None
                    seen.add(trial["product"])
                    last_months = trial["months"]
                    trials.append(trial)
                return trials + [ultra]
            except (ValueError, TypeError, AttributeError):
                return None
    return None


def review_text(rows, account):
    ultra = rows[-1]
    trials = rows[:-1]
    price = ultra["phases"][0]
    label = ULTRA_LABELS[ultra["product"]]
    # Keep this short: the approval modal only shows the first screenful
    # before scrolling, and the terminal preview checks the warning is visible.
    lines = [WARNING, f"Account: {account}"]
    if trials:
        lines.append(f"Pro free trials in this checkout ({len(trials)}, $0 today):")
        for trial in trials:
            months = trial.get("months") or period_to_months(trial["phases"][0]["period"])
            count = int(round(months))
            unit = "month" if count == 1 else "months"
            lines.append(f"- {trial['product']}: {count} {unit} · {trial['phases'][0]['formatted']}")
    lines.append(f"Ultra {label}: {price['formatted']} ({price['currency']}) per month — added last.")
    if trials:
        lines.append(f"Due today per Play: {price['formatted']} — every Pro trial above is $0 today; "
                     "trials renew at their own paid phase afterwards.")
    else:
        lines.append(f"Due today per Play: {price['formatted']} (Ultra only; no eligible Pro trials observed).")
    lines.append("Confirm in Google Play: its total and renewal date are authoritative. "
                 "Continue only opens checkout.")
    return "\n".join(lines)


def run(serial, account, *, product=ULTRA, approved=None, bridge_factory=_open_bridge, prepare=None):
    if product not in ULTRA_LABELS or not SERIAL.fullmatch(serial) or not ACCOUNT.fullmatch(account):
        return 1
    try:
        if prepare:
            prepare(serial)
        with bridge_factory(serial, account) as bridge:
            rows = select_offers(bridge.query(query_products(product)), product)
            public = public_rows(rows)
            if approved is None:
                print(SCAN + json.dumps(public, ensure_ascii=True))
                return 0
            if approved != approval_digest(public):
                print(CHANGED)
                return 2
            result = bridge.launch({"action": "launch", "stage": "ultra-stack",
                                    "oldToken": "", "items": [{"product": r["product"],
                                    "offerToken": r["token"], "keep": False} for r in rows],
                                    "expectedProducts": [r["product"] for r in rows]}) or {}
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
