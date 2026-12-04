#!/usr/bin/env python3
"""Integrated Google AI Pro free-trial stacking for the ePlus toolkit.

Uses the dashboard-selected device. Does not run standalone; called from TUI.
Reuses root multiline_ultra Frida bridge. User must still confirm in Google UI.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

# Ensure repo root is on path so we can import multiline_ultra
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CANDIDATE_SKUS = [
    "g1.2tb.ai.18months_eft",
    "g1.2tb.ai.15months_eft",
    "g1.2tb.ai.12months_eft",
    "g1.2tb.ai.9months_eft",
    "g1.2tb.ai.6months_eft",
    "g1.2tb.ai.4months_eft",
    "g1.2tb.ai.3months_eft",
    "g1.2tb.ai.2months_eft",
    "g1.2tb.ai.1month_eft",
    "g1.2tb.ai.subs_variant",
    "g1.5tb.ai.12months_eft",
    "g1.5tb.ai.6months_eft",
    "g1.30tb.ai.12months_eft",
    "g1.play.2tb.ai",
    "g1.play.2tb.ai.student",
    "g1.play.ai",
    "g1.ai.2tb.12months_eft",
    "g1.ai.5tb.12months_eft",
    "g1.gemini.2tb.12months_eft",
]

_PERIOD_RE = re.compile(r"P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?")


def period_to_months(period: str | None) -> float:
    if not period:
        return 0.0
    m = _PERIOD_RE.fullmatch(str(period).strip())
    if not m:
        return 0.0
    years = int(m.group(1) or 0)
    months = int(m.group(2) or 0)
    weeks = int(m.group(3) or 0)
    days = int(m.group(4) or 0)
    return years * 12 + months + weeks * 7 / 30.0 + days / 30.0


def months_label(months: float) -> str:
    if months <= 0:
        return "?"
    if abs(months - round(months)) < 0.01:
        n = int(round(months))
        if n % 12 == 0 and n >= 12:
            return f"{n} months ({n // 12} years)"
        return f"{n} months"
    return f"{months:.1f} months"


def scan_and_maybe_launch(serial: str, *, launch: bool = False) -> str:
    """Scan candidate free-trial SKUs. Optionally launch multi-item checkout.

    Returns human-readable output. Does not claim eligibility or success.
    """
    lines: list[str] = []
    try:
        import multiline_ultra as M
        # Force the selected serial; bypass any internal picker
        if hasattr(M, "plan_a_device"):
            device = M.plan_a_device
            device.SERIAL = serial
            device.pick_device = lambda: None
    except Exception as exc:
        return f"[X] Cannot import billing bridge: {exc}\nKeep Google One open and ensure Frida/billing module is ready."

    lines.append(f"Device: {serial}")
    lines.append(f"Querying {len(CANDIDATE_SKUS)} candidate Pro trial SKUs...")

    try:
        with M.FridaBridge() as bridge:
            offers = bridge.query(CANDIDATE_SKUS)
    except Exception as exc:
        return "\n".join(lines + [f"[X] Query failed: {exc}", "Common: network, Play not ready, Frida dropped."])

    lines.append(f"Returned {len(offers)} offers.")

    trials = []
    seen = set()
    for row in offers:
        prod = row.get("product")
        token = row.get("token")
        if not prod or not token or prod in seen:
            continue
        phases = row.get("phases")
        if not isinstance(phases, list) or not phases:
            continue
        head = phases[0]
        try:
            micros = int(head.get("micros") or -1)
        except (TypeError, ValueError):
            continue
        if micros != 0:
            continue
        period = head.get("period")
        months = period_to_months(period)
        if months <= 0:
            continue
        seen.add(prod)
        trials.append({
            "product": prod,
            "offerId": row.get("id") or "(base)",
            "token": token,
            "period": period,
            "months": months,
        })

    trials.sort(key=lambda x: x["months"])

    if not trials:
        lines.append("No usable zero-price first-phase trials observed.")
        return "\n".join(lines)

    lines.append("")
    lines.append("Available free-trial phases (sorted short → long):")
    lines.append(f"{'#':<3} {'SKU':<32} {'Offer':<16} Duration")
    lines.append("-" * 70)
    for i, t in enumerate(trials, 1):
        lines.append(f"{i:<3} {t['product']:<32} {t['offerId']:<16} {months_label(t['months'])}")
    lines.append("-" * 70)
    span = trials[-1]["months"]
    lines.append(f"Total {len(trials)} items. Longest {months_label(span)}, shortest {months_label(trials[0]['months'])}.")
    lines.append("Periods are individual; not additive. Check official terms.")

    if not launch:
        lines.append("\n(--scan only; no checkout opened)")
        return "\n".join(lines)

    # Launch multi-item
    items = [{"product": t["product"], "offerToken": t["token"], "keep": False} for t in trials]
    msg = {
        "action": "launch",
        "stage": "stack-trials",
        "oldToken": "",
        "items": items,
        "expectedProducts": [t["product"] for t in trials],
    }
    lines.append(f"\nLaunching checkout with {len(items)} trial items...")
    try:
        with M.FridaBridge() as bridge:
            bridge.launch(msg)
        lines.append("Checkout launched on device.")
        lines.append("In the emulator:")
        lines.append("  • Confirm title shows Google AI Pro + additional items")
        lines.append("  • Due today must be US$0.00")
        lines.append("  • Tap Subscribe, then confirm again on the final page")
        lines.append("  • Do not disconnect network during the ~15s processing")
        lines.append("No purchase is confirmed by the toolkit. Verify in Google Play.")
    except Exception as exc:
        lines.append(f"[X] Launch failed: {exc}")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Pro trial stacking (toolkit-integrated)")
    parser.add_argument("--serial", required=True, help="ADB serial selected in the dashboard")
    parser.add_argument("--scan", action="store_true", help="Scan only; do not launch")
    parser.add_argument("--launch", action="store_true", help="Scan then launch multi-item checkout")
    args = parser.parse_args(argv)
    launch = args.launch and not args.scan
    output = scan_and_maybe_launch(args.serial, launch=launch)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
