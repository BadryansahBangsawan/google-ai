# Step 1: Plan A monthly plans

**Check Device & Offers** uses one read-only query for the Plan A catalog:

| Product | SKU |
| --- | --- |
| 30 GB | `g1.30gb` |
| Gmail add-on | `g1.workspace_addon` |
| Ultra | `g1.ai.pro` |

The offer list shows the single-phase paid monthly plans that Google Play returns. Their availability and pricing can vary by account, region and time. The results establish neither eligibility nor a successful subscription. Check the active Play account and review the actual terms in Google Play before separately approving any paid stage.

Use **Stop check** or Exit to request cancellation. Device and account changes invalidate the current check. Step 1 reads existing configuration and may run Android environment preflight. It never opens checkout.

On Windows, Step 1 uses the Plan A BillingClient 9.1.0 catalog and waits for its query result. You can select Steps 2–4 directly. The approval dialog shows the active or explicitly selected Play profile. Each paid step verifies that profile before opening checkout. The catalog itself only reads product details. The standalone `sku_check_runner.py` remains a diagnostic for explicit SKU queries.

## Adding a new SKU

All Google Play product IDs (SKUs) and offer IDs live in one file: [`assets/catalog/sku_catalog.json`](../assets/catalog/sku_catalog.json). `sku_catalog.py` loads and strictly validates it; `ultra0.py`, `multiline_ultra.py`, `pro_trials.py`, `pro_trial_stack.py`, `offer_discovery.py`, `macos_runner.py`, `tui_core.py`, `query_sku.py`, `run-all.ps1` and the Frida hook all read their IDs from it. Do not add product IDs to the Python, PowerShell or JavaScript sources.

| Goal | Edit in `sku_catalog.json` |
| --- | --- |
| Offer a new Pro trial product in the **Pro** tab (scan, then approved checkout) | Append the ID to `pro_trials.products` (maximum 30). |
| Google changes the offer ID of a paid step | Change `offer_id` (and `name` if needed) of that step in `pro_checkout.stages`. |
| Google changes the Pro checkout product | Change `pro_checkout.product`. |
| Plan A products change | Change `plan_a.base`, `plan_a.gmail_addon` or `plan_a.ultra`. |
| Mark a different product with the 15-month Antigravity warning | Change `display.pro_15_month_product`. |

Rules enforced by `sku_catalog.py` (an invalid catalog stops every tool before any query or checkout):

- Product IDs must start with `g1.`, followed by 3–128 characters (6–131 characters total). The first suffix character must be a lowercase ASCII letter or digit; subsequent characters may be lowercase ASCII letters, digits, `.`, `_` or `-`.
- Offer IDs must contain 1–128 ASCII letters (upper or lowercase), digits, `.`, `_` or `-`. No duplicates are allowed within a product list or checkout offer list.
- `pro_checkout.stages` always defines exactly Steps 2, 3, 4 and 5 in order. Only Step 2 has `"stack": false`; only Step 5 is `"optional": true`. Plan names (`pro12`, `pro6`, …) are CLI identifiers; keep them stable.
- Checkout durations are fixed by step: Step 2 = 12 months; Steps 3–5 = 6 months. The catalog rejects any other mapping because checkout-text verification supports only these durations.

The same product-ID pattern from `sku_check_core.py` is used by catalog loading, Pro scan parsing and approved-launch validation.

For automatic subscription updates, the existing BillingClient purchase query checks the exact configured product. A private ownership-row identifier (including a legacy abbreviated identifier) is not treated as proof of that product. If the billing query cannot identify the matching subscription, the update must stop. This is an intentional safety change from the older private-database lookup; it is not a behavior-preserving refactor of the `main` payment flow. Offline tests establish neither real-device compatibility nor successful billing. Before merging this change into a release branch, verify the existing-subscription lookup on a supported device and the correct account using a non-charging test environment. If the matching subscription cannot be verified, stop rather than retrying with an ambiguous identifier.

> **Billing safety:** a product in `pro_trials` is scanned read-only by `pro_trials.py`, and the dashboard **Pro** tab (`pro_trial_stack.py --launch`) can open ONE Google Play checkout containing the zero-priced offers you approve. That checkout can lead to real charges after the free phase. The toolkit re-queries before launching, refuses products that are not in the catalog or no longer show a zero-priced first phase, verifies the selected device and Play account, and never taps Subscribe. You must review and confirm in Google Play yourself. Adding a product never creates a new numbered Step; paid Steps 2–5 still require separate approval, the current Google Play account check, the exact offer ID and a zero-priced first phase. None of this proves eligibility or a free subscription.

After editing, run `python -m unittest tests.test_sku_catalog -v` (or the full test suite) before opening a Draft PR targeting `dev`.

## Historical CI screenshots and tests

See [PR #85](https://github.com/hoangsvit/google-ai/pull/85), the **Terminal UI previews** comment. GitHub Actions captures the actual running Textual dashboard with synthetic data and posts the images directly:

- `09-step1-sku-offers.png`: one Step 1 button, supported offers and read-only SKU metadata.
- `10-step1-sku-missing.png`: synthetic missing SKU and no-offer statuses.
- `11-step1-discovered-offers.png`: the supported optional Step 5 is visible in a synthetic scan; unsupported offers are not shown as extra steps.
