# Experimental Ultra single checkout

The Ultra tab now offers a paid monthly checkout with an explicit review of the currently observed local price. Choose Ultra 30 TB (`g1.ai.pro`) or Ultra 20 TB (`g1.20tb.v2`) before clicking **Run this step**, matching the Pro tab. The status shows Ready, Scanning, Review, and Completed or Failed. Completed means checkout opened, not a confirmed purchase. The toolkit checks the price automatically and shows a confirmation before requesting checkout. The archive lists both as monthly candidates; actual availability and pricing depend on Google Play. Each checkout contains only the selected eligible SKU. Scan does not open checkout. Continue rechecks the reviewed offer, and Google Play remains responsible for final confirmation and eligibility.

**Warning:** Ultra is not free. Google Play may charge the full local monthly price, and terms can vary by account or country. Refunds are not guaranteed. Check the total due and renewal date. No automatic Subscribe action occurs. A successful checkout launch does not establish activation.

The source archive describes a mixed Pro-trial/Ultra bundle; its claimed combined eligibility has not been verified, so this implementation only requests the regular paid Ultra offer. Legacy steps remain accessible explicitly for existing workflows. The Pro tab is unchanged.

Live Android checkout has not been verified. Offline tests mock the billing bridge.
