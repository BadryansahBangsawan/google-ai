# Experimental Ultra one-shot bundle checkout

The Ultra tab now follows the source archive's one-shot flow. Choose Ultra 30 TB (`g1.ai.pro`) or Ultra 20 TB (`g1.20tb.v2`) before clicking **Run this step**, matching the Pro tab. Scan queries the 17 Pro trial candidates plus the selected Ultra product, keeps every trial whose first pricing phase is $0, sorts those trials shortest-first, and appends the single paid Ultra offer last. One Google Play checkout is then opened with the whole bundle, in that order. The 15-month and 18-month trial offers are excluded twice over — they are never queried, and any offer whose computed period is 15 or 18 months is dropped — because either one makes the whole Play checkout fail.

The status shows Ready, Scanning, Review, and Completed or Failed. Completed means checkout opened, not a confirmed purchase. Scan does not open checkout. The review screen lists every trial in the bundle, the Ultra price, and the amount due today. Continue re-queries the bundle and refuses to open checkout if anything changed since the review. Google Play remains responsible for final confirmation and eligibility.

**Warning:** Ultra is not free. Google Play may charge the full local monthly Ultra price today; the bundled Pro trials are $0 today and renew at their own paid phase afterwards. Terms can vary by account or country. Refunds are not guaranteed. Check every item, the total due today, and the renewal dates in Google Play. No automatic Subscribe action occurs. A successful checkout launch does not establish activation.

The archive reports this bundle working on a Japanese-region account (seven $0 Pro trials plus Ultra 30 TB at JP¥32,000 due today). That combined result has not been verified with this implementation on a live account. Legacy steps remain accessible explicitly for existing workflows. The Pro tab is unchanged.

Live Android checkout has not been verified. Offline tests mock the billing bridge.
