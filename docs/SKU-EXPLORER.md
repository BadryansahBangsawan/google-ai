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

## Historical CI screenshots and tests

See [PR #85](https://github.com/hoangsvit/google-ai/pull/85), the **Terminal UI previews** comment. GitHub Actions captures the actual running Textual dashboard with synthetic data and posts the images directly:

- `09-step1-sku-offers.png`: one Step 1 button, supported offers and read-only SKU metadata.
- `10-step1-sku-missing.png`: synthetic missing SKU and no-offer statuses.
- `11-step1-discovered-offers.png`: the supported optional Step 5 is visible in a synthetic scan; unsupported offers are not shown as extra steps.
